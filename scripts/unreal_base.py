"""
Socket client utilities for Unreal Engine tool calls.
"""

from __future__ import annotations

import json
import logging
import os
import socket
from typing import Any, Dict, Optional


LOGGER_NAME = "UnrealMCP"
DEFAULT_UNREAL_HOST = "127.0.0.1"
DEFAULT_UNREAL_PORT = 55557
DEFAULT_TIMEOUT_SECONDS = 500.0


def _configure_logging() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    return logger


logger = _configure_logging()


class UnrealConnection:
    """Socket client for Unreal tool commands."""

    def __init__(self) -> None:
        self.unreal_host = os.getenv("UNREAL_BRIDGE_HOST", DEFAULT_UNREAL_HOST)
        self.unreal_port = int(os.getenv("UNREAL_BRIDGE_PORT", str(DEFAULT_UNREAL_PORT)))
        self.timeout = float(os.getenv("UNREAL_BRIDGE_TIMEOUT", str(DEFAULT_TIMEOUT_SECONDS)))
        self.connected = False

    def _connect(self) -> socket.socket:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)
        sock.connect((self.unreal_host, self.unreal_port))
        return sock

    def connect(self) -> bool:
        try:
            with self._connect():
                self.connected = True
                return True
        except OSError as exc:
            logger.warning(
                "Failed to connect to Unreal bridge at %s:%s: %s",
                self.unreal_host,
                self.unreal_port,
                exc,
            )
            self.connected = False
            return False

    def disconnect(self) -> None:
        self.connected = False

    def _receive_full_response(self, sock: socket.socket, buffer_size: int = 4096) -> bytes:
        chunks: list[bytes] = []
        sock.settimeout(self.timeout)

        while True:
            chunk = sock.recv(buffer_size)
            if not chunk:
                if not chunks:
                    raise RuntimeError("Connection closed before receiving data")
                break

            chunks.append(chunk)
            data = b"".join(chunks)
            try:
                json.loads(data.decode("utf-8"))
                return data
            except json.JSONDecodeError:
                continue

        data = b"".join(chunks)
        json.loads(data.decode("utf-8"))
        return data

    @staticmethod
    def _normalize_response(response: Dict[str, Any]) -> Dict[str, Any]:
        if response.get("status") == "error":
            error_message = response.get("error") or response.get("message", "Unknown Unreal error")
            if "error" not in response:
                response["error"] = error_message
            return response

        if response.get("success") is False:
            error_message = response.get("error") or response.get("message", "Unknown Unreal error")
            return {
                "status": "error",
                "error": error_message,
            }

        return response

    def send_command(
        self,
        command: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        command_obj = {
            "type": command,
            "params": params or {},
        }

        try:
            with self._connect() as sock:
                payload = json.dumps(command_obj).encode("utf-8")
                logger.info("Sending Unreal command '%s'", command)
                sock.sendall(payload)
                response_data = self._receive_full_response(sock)
                self.connected = True
        except Exception as exc:
            self.connected = False
            logger.error("Socket request for Unreal command '%s' failed: %s", command, exc)
            return {
                "status": "error",
                "error": str(exc),
            }

        try:
            payload = json.loads(response_data.decode("utf-8"))
        except Exception as exc:
            logger.error("Invalid Unreal response for '%s': %s", command, exc)
            return {
                "status": "error",
                "error": f"Invalid Unreal response: {exc}",
            }

        return self._normalize_response(payload)


_unreal_connection: Optional[UnrealConnection] = None


def get_unreal_connection() -> Optional[UnrealConnection]:
    """Get a shared socket client instance for Unreal tool calls."""
    global _unreal_connection

    try:
        if _unreal_connection is None:
            _unreal_connection = UnrealConnection()
            if not _unreal_connection.connect():
                logger.warning("Could not connect to Unreal bridge")
                _unreal_connection = None
        elif not _unreal_connection.connect():
            logger.warning("Existing Unreal bridge connection is no longer healthy")
            _unreal_connection.disconnect()
            _unreal_connection = UnrealConnection()
            if not _unreal_connection.connect():
                logger.warning("Could not reconnect to Unreal bridge")
                _unreal_connection = None

        return _unreal_connection
    except Exception as exc:
        logger.error("Error getting Unreal bridge connection: %s", exc)
        return None
