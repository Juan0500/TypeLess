"""Atajo global registrado mediante la API nativa de Windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from threading import Event, Lock, Thread, current_thread
from time import sleep
from typing import Protocol

from typeless.application.ports import ActionHandler, ErrorHandler


_HOTKEY_ID = 0x5459
_MOD_ALT = 0x0001
_MOD_CONTROL = 0x0002
_MOD_NOREPEAT = 0x4000
_VK_CONTROL = 0x11
_VK_MENU = 0x12
_VK_T = 0x54
_WM_HOTKEY = 0x0312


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
    """Reserva Ctrl+Alt+T y activa la inserción tras liberar sus teclas."""

    def __init__(
        self,
        shortcut: str = "Ctrl+Alt+T",
        api: HotkeyApi | None = None,
        release_delay: float = 0.20,
    ) -> None:
        self._shortcut = shortcut
        self._api = api or WindowsHotkeyApi()
        self._release_delay = release_delay
        self._thread: Thread | None = None
        self._thread_id: int | None = None
        self._stop_requested = Event()
        self._ready = Event()
        self._startup_error: RuntimeError | None = None
        self._lock = Lock()

    @property
    def shortcut(self) -> str:
        return self._shortcut

    def start(self, on_activate: ActionHandler, on_error: ErrorHandler) -> None:
        with self._lock:
            if self._thread is not None:
                return
            self._stop_requested.clear()
            self._ready.clear()
            self._startup_error = None
            worker = Thread(
                target=self._message_loop,
                args=(on_activate, on_error),
                name="typeless-hotkey-windows",
                daemon=True,
            )
            self._thread = worker

        worker.start()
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
            self._thread = None
            self._thread_id = None
            self._stop_requested.set()
        if thread_id is not None:
            self._api.post_quit(thread_id)
        if worker is not None and worker is not current_thread():
            worker.join(timeout=2)

    def _message_loop(
        self, on_activate: ActionHandler, on_error: ErrorHandler
    ) -> None:
        self._thread_id = self._api.get_current_thread_id()
        modifiers = _MOD_CONTROL | _MOD_ALT | _MOD_NOREPEAT
        if not self._api.register_hotkey(_HOTKEY_ID, modifiers, _VK_T):
            self._startup_error = RuntimeError(
                "Ctrl+Alt+T ya está ocupado por otra aplicación."
            )
            self._ready.set()
            return

        self._ready.set()
        try:
            while not self._stop_requested.is_set():
                status, message, parameter = self._api.get_message()
                if status == 0:
                    return
                if status < 0:
                    on_error()
                    return
                if message != _WM_HOTKEY or parameter != _HOTKEY_ID:
                    continue
                if not self._wait_for_release():
                    return
                try:
                    if self._release_delay:
                        sleep(self._release_delay)
                    on_activate()
                except Exception:
                    on_error()
        finally:
            self._api.unregister_hotkey(_HOTKEY_ID)

    def _wait_for_release(self) -> bool:
        monitored_keys = (_VK_CONTROL, _VK_MENU, _VK_T)
        while any(self._api.is_key_pressed(key) for key in monitored_keys):
            if self._stop_requested.wait(timeout=0.01):
                return False
        return True
