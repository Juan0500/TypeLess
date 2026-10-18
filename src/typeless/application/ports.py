"""Contratos entre los casos de uso y las integraciones externas."""

from collections.abc import Callable
from typing import Protocol

from typeless.domain import InputEvent
from typeless.domain.fragments import StoredFragment
from typeless.domain.shortcuts import Shortcut, ShortcutBinding


EventHandler = Callable[[InputEvent], None]
ErrorHandler = Callable[[], None]
ActionHandler = Callable[[], None]
ShortcutHandler = Callable[[ShortcutBinding], None]


class KeyboardCapturePort(Protocol):
    def start(self, on_event: EventHandler, on_error: ErrorHandler) -> None: ...

    def stop(self) -> None: ...


class TextInjectorPort(Protocol):
    def inject(self, text: str) -> None: ...


class HotkeyPort(Protocol):
    @property
    def shortcut(self) -> str: ...

    def configure(self, bindings: tuple[ShortcutBinding, ...], on_shortcut: ShortcutHandler) -> None: ...

    def start(self, on_activate: ActionHandler, on_error: ErrorHandler) -> None: ...

    def stop(self) -> None: ...


class DataProtectorPort(Protocol):
    def protect(self, data: bytes) -> bytes: ...

    def unprotect(self, data: bytes) -> bytes: ...


class FragmentRepositoryPort(Protocol):
    def list_all(self) -> tuple[StoredFragment, ...]: ...

    def get(self, identifier: str) -> StoredFragment: ...

    def save(self, fragment: StoredFragment) -> None: ...

    def delete(self, identifier: str) -> None: ...

    def assign_shortcut(self, identifier: str, shortcut: Shortcut | None) -> None: ...

