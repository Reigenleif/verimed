from __future__ import annotations

from collections.abc import Callable


class ToolBox:
    def __init__(self, tools: dict[str, Callable[..., object]] | None = None) -> None:
        self.tools = tools or {}

    def register(self, name: str, tool: Callable[..., object]) -> None:
        self.tools[name] = tool

    def call(self, name: str, *args: object, **kwargs: object) -> object:
        return self.tools[name](*args, **kwargs)