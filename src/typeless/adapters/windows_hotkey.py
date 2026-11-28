"""Atajo global registrado mediante la API nativa de Windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from threading import Event, Lock, Thread, current_thread
from typing import Protocol

from typeless.application.ports import ActionHandler, ErrorHandler, ShortcutHandler
from typeless.domain.shortcuts import (
    DuplicateShortcutError, HotkeyRegistrationError, ShortcutBinding, ShortcutValidationError,
)


_HOTKEY_ID = 0x5459
_MOD_ALT = 0x0001
_MOD_CONTROL = 0x0002
_MOD_SHIFT = 0x0004
_MOD_NOREPEAT = 0x4000
_VK_MENU = 0x12
_VK_CONTROL = 0x11
_VK_SHIFT = 0x10
_VK_F8 = 0x77
_WM_HOTKEY = 0x0312


def shortcut_virtual_key(binding: ShortcutBinding) -> int:
    key = binding.shortcut.key
    return 0x70 + int(key[1:]) - 1 if key.startswith("F") and len(key) > 1 else ord(key)


def shortcut_modifiers(binding: ShortcutBinding) -> int:
    modifiers = _MOD_NOREPEAT | _MOD_CONTROL | _MOD_SHIFT
    return modifiers | _MOD_ALT if binding.shortcut.alt else modifiers


def shortcut_release_keys(binding: ShortcutBinding, virtual_key: int) -> tuple[int, ...]:
    keys = (virtual_key, _VK_CONTROL, _VK_SHIFT)
    return (*keys, _VK_MENU) if binding.shortcut.alt else keys


class HotkeyApi(Protocol):
    def register_hotkey(self, identifier: int, modifiers: int, key: int) -> bool: ...

    def unregister_hotkey(self, identifier: int) -> None: ...

    def get_current_thread_id(self) -> int: ...

    def get_message(self) -> tuple[int, int, int]: ...

    def post_quit(self, thread_id: int) -> None: ...

    def is_key_pressed(self, virtual_key: int) -> bool: ...


class WindowsHotkeyApi:
    def __init__(self) -> None:
        self._user32 = ctypes.WinDLL("user32", use_last_error=True)
        self._kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        self._user32.RegisterHotKey.argtypes = (
            wintypes.HWND,
            ctypes.c_int,
            wintypes.UINT,
            wintypes.UINT,
        )
        self._user32.RegisterHotKey.restype = wintypes.BOOL
        self._user32.UnregisterHotKey.argtypes = (wintypes.HWND, ctypes.c_int)
        self._user32.UnregisterHotKey.restype = wintypes.BOOL
        self._user32.GetMessageW.argtypes = (
            ctypes.POINTER(wintypes.MSG),
            wintypes.HWND,
            wintypes.UINT,
            wintypes.UINT,
        )
        self._user32.GetMessageW.restype = wintypes.BOOL
        self._user32.PostThreadMessageW.argtypes = (
            wintypes.DWORD,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
        )
        self._user32.PostThreadMessageW.restype = wintypes.BOOL
        self._user32.GetAsyncKeyState.argtypes = (ctypes.c_int,)
        self._user32.GetAsyncKeyState.restype = ctypes.c_short
        self._kernel32.GetCurrentThreadId.restype = wintypes.DWORD

    def register_hotkey(self, identifier: int, modifiers: int, key: int) -> bool:
        return bool(self._user32.RegisterHotKey(None, identifier, modifiers, key))

    def unregister_hotkey(self, identifier: int) -> None:
        self._user32.UnregisterHotKey(None, identifier)

    def get_current_thread_id(self) -> int:
        return int(self._kernel32.GetCurrentThreadId())

    def get_message(self) -> tuple[int, int, int]:
        message = wintypes.MSG()
        status = int(self._user32.GetMessageW(ctypes.byref(message), None, 0, 0))
        return status, int(message.message), int(message.wParam)

    def post_quit(self, thread_id: int) -> None:
        self._user32.PostThreadMessageW(thread_id, 0x0012, 0, 0)

    def is_key_pressed(self, virtual_key: int) -> bool:
        return bool(self._user32.GetAsyncKeyState(virtual_key) & 0x8000)


class WindowsGlobalHotkey:
    """Reserva F8 y las asociaciones en un único hilo de mensajes."""

    def __init__(
        self,
        api: HotkeyApi | None = None,
        release_delay: float = 0.20,
    ) -> None:
        self._shortcut = "F8"
        self._api = api or WindowsHotkeyApi()
        self._release_delay = release_delay
        self._thread: Thread | None = None
        self._thread_id: int | None = None
        self._stop_requested = Event()
        self._ready = Event()
        self._startup_error: RuntimeError | None = None
        self._lock = Lock()
        self._bindings: tuple[ShortcutBinding, ...] = ()
        self._on_shortcut: ShortcutHandler = lambda binding: None

    @property
    def shortcut(self) -> str:
        return self._shortcut

    def configure(self, bindings: tuple[ShortcutBinding, ...], on_shortcut: ShortcutHandler) -> None:
        bindings = tuple(bindings)
        if any(not isinstance(binding, ShortcutBinding) or not binding.fragment_id for binding in bindings):
            raise ShortcutValidationError("Se requiere una asociación válida.")
        if len({binding.shortcut for binding in bindings}) != len(bindings):
            raise DuplicateShortcutError()
        if len({binding.fragment_id for binding in bindings}) != len(bindings):
            raise ShortcutValidationError("Solo se admite un atajo por fragmento.")
        with self._lock:
            if self._thread is not None:
                raise RuntimeError("Detén el registro antes de cambiar los atajos.")
            self._bindings = bindings
            self._on_shortcut = on_shortcut

    def start(self, on_activate: ActionHandler, on_error: ErrorHandler) -> None:
        with self._lock:
            if self._thread is not None:
                if self._thread.is_alive():
                    if self._stop_requested.is_set():
                        raise RuntimeError("El atajo global todavía se está deteniendo.")
                    return
                self._thread = None
            self._stop_requested.clear()
            self._ready.clear()
            self._startup_error = None
            worker = Thread(
                target=self._message_loop,
                args=(on_activate, on_error, self._bindings, self._on_shortcut),
                name="typeless-hotkey-windows",
                daemon=True,
            )
            self._thread = worker

        try:
            worker.start()
        except Exception:
            with self._lock:
                self._thread = None
            raise RuntimeError("No fue posible iniciar el servicio de atajos.") from None
        if not self._ready.wait(timeout=2):
            self.stop()
            raise RuntimeError("Windows no respondió al registrar el atajo global.")
        if self._startup_error is not None:
            self.stop()
            raise self._startup_error

    def stop(self) -> None:
        with self._lock:
            worker = self._thread
            thread_id = self._thread_id
            self._stop_requested.set()
        if thread_id is not None:
            self._api.post_quit(thread_id)
        if worker is not None and worker is not current_thread():
            worker.join(timeout=2)
            if worker.is_alive():
                raise RuntimeError("El atajo global no terminó de detenerse.")
        with self._lock:
            if worker is None or not worker.is_alive():
                self._thread = None
                self._thread_id = None

    def _message_loop(
        self, on_activate: ActionHandler, on_error: ErrorHandler,
        bindings: tuple[ShortcutBinding, ...], on_shortcut: ShortcutHandler,
    ) -> None:
        registered: list[int] = []
        try:
            self._thread_id = self._api.get_current_thread_id()
            registrations = {_HOTKEY_ID: ("F8", _MOD_NOREPEAT, _VK_F8, (_VK_F8,), None)}
            for offset, binding in enumerate(bindings, start=1):
                virtual_key = shortcut_virtual_key(binding)
                registrations[_HOTKEY_ID + offset] = (
                    str(binding.shortcut), shortcut_modifiers(binding),
                    virtual_key, shortcut_release_keys(binding, virtual_key), binding,
                )
            for identifier, (combination, modifiers, key, _, _) in registrations.items():
                if self._stop_requested.is_set():
                    self._startup_error = RuntimeError("Se interrumpió el registro de atajos.")
                    return
                if not self._api.register_hotkey(identifier, modifiers, key):
                    self._startup_error = HotkeyRegistrationError(combination)
                    return
                registered.append(identifier)
            self._ready.set()
            while not self._stop_requested.is_set():
                status, message, parameter = self._api.get_message()
                if status == 0:
                    if not self._stop_requested.is_set():
                        self._report_error(on_error)
                    return
                if status < 0:
                    self._report_error(on_error)
                    return
                if message != _WM_HOTKEY or parameter not in registrations:
                    continue
                _, _, _, release_keys, binding = registrations[parameter]
                if not self._wait_for_release(release_keys):
                    return
                try:
                    if self._stop_requested.wait(timeout=self._release_delay):
                        return
                    if binding is None:
                        on_activate()
                    else:
                        on_shortcut(binding)
                except Exception:
                    self._report_error(on_error)
        except Exception:
            if not self._ready.is_set():
                self._startup_error = RuntimeError("No fue posible registrar el atajo global.")
            elif not self._stop_requested.is_set():
                self._report_error(on_error)
        finally:
            for identifier in reversed(registered):
                try:
                    self._api.unregister_hotkey(identifier)
                except Exception:
                    self._report_error(on_error)
            self._ready.set()

    @staticmethod
    def _report_error(on_error: ErrorHandler) -> None:
        try:
            on_error()
        except Exception:
            pass

    def _wait_for_release(self, keys: tuple[int, ...] = (_VK_F8,)) -> bool:
        if self._stop_requested.is_set():
            return False
        while any(self._api.is_key_pressed(key) for key in keys):
            if self._stop_requested.wait(timeout=0.01):
                return False
        return True
