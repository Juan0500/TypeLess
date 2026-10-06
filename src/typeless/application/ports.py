"""Contratos entre los casos de uso y las integraciones externas."""

from collections.abc import Callable
from typing import Protocol

from typeless.domain import InputEvent


EventHandler = Callable[[InputEvent], None]
ErrorHandler = Callable[[], None]
ActionHandler = Callable[[], None]


class KeyboardCapturePort(Protocol):
    def start(self, on_event: EventHandler, on_error: ErrorHandler) -> None: ...

    def stop(self) -> None: ...


class TextInjectorPort(Protocol):
    def inject(self, text: str) -> None: ...


class HotkeyPort(Protocol):
    @property
    def shortcut(self) -> str: ...

    def start(self, on_activate: ActionHandler, on_error: ErrorHandler) -> None: ...

    def stop(self) -> None: ...

