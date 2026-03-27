from __future__ import annotations

from importlib import import_module
from inspect import isfunction
from typing import Any, Callable


ToolFunc = Callable[..., Any]

_TOOL_MODULES = (
    "editor_tools",
    "blueprint_tools",
    "node_tools",
    "umg_tools",
    "project_tools",
)
_TOOL_CACHE: dict[str, ToolFunc] | None = None


def _load_tools() -> dict[str, ToolFunc]:
    tools: dict[str, ToolFunc] = {}
    for module_name in _TOOL_MODULES:
        module = import_module(f"{__name__}.{module_name}")
        for attr_name, attr_value in vars(module).items():
            if attr_name.startswith("_"):
                continue
            if not isfunction(attr_value):
                continue
            if attr_value.__module__ != module.__name__:
                continue
            tools[attr_name] = attr_value
    return tools


def get_tool(name: str) -> ToolFunc | None:
    global _TOOL_CACHE
    if _TOOL_CACHE is None:
        _TOOL_CACHE = _load_tools()
    return _TOOL_CACHE.get(name)
