from __future__ import annotations

import argparse
import json
import logging
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from scripts.tools import get_tool
else:
    from .tools import get_tool


LOGGER_NAME = "UnrealHTTP"
DEFAULT_SERVER_HOST = "127.0.0.1"
DEFAULT_SERVER_PORT = 8000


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


def _normalize_result(result: Any) -> dict[str, Any]:
    if isinstance(result, dict):
        if "status" not in result and "success" not in result:
            result["success"] = True
        return result
    return {"success": True, "result": result}


def create_handler() -> type[BaseHTTPRequestHandler]:
    class ToolHTTPRequestHandler(BaseHTTPRequestHandler):
        def _send_json(self, status_code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json_body(self) -> dict[str, Any] | None:
            content_length = int(self.headers.get("Content-Length", "0") or 0)
            if content_length == 0:
                return {}

            raw_body = self.rfile.read(content_length)
            if not raw_body:
                return {}

            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except json.JSONDecodeError:
                return None

            if isinstance(payload, dict):
                return payload
            return None

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            if not path.startswith("/tools/"):
                self._send_json(404, {"status": "error", "error": "Not found"})
                return

            tool_name = path.removeprefix("/tools/")
            if not tool_name:
                self._send_json(400, {"status": "error", "error": "Missing tool name"})
                return

            payload = self._read_json_body()
            if payload is None:
                self._send_json(400, {"status": "error", "error": "Request body must be a JSON object"})
                return

            tool = get_tool(tool_name)
            if tool is None:
                self._send_json(404, {"status": "error", "error": f"Unknown tool: {tool_name}"})
                return

            try:
                result = tool(**payload)
            except TypeError as exc:
                self._send_json(400, {"status": "error", "error": f"Invalid arguments for {tool_name}: {exc}"})
                return
            except Exception as exc:
                logger.exception("Tool '%s' failed", tool_name)
                self._send_json(500, {"status": "error", "error": str(exc)})
                return

            self._send_json(200, _normalize_result(result))

        def do_GET(self) -> None:
            self._send_json(404, {"status": "error", "error": "Not found"})

        def log_message(self, fmt: str, *args: Any) -> None:
            logger.info("%s - %s", self.address_string(), fmt % args)

    return ToolHTTPRequestHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Unreal tool HTTP server.")
    parser.add_argument("--host", default=DEFAULT_SERVER_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_SERVER_PORT)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), create_handler())
    logger.info("Starting Unreal HTTP server on http://%s:%s", args.host, args.port)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Stopping Unreal HTTP server")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
