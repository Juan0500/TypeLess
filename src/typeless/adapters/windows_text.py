"""Inyección exacta de texto mediante la API nativa de Windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from time import sleep
from typing import Protocol


_INPUT_KEYBOARD = 1
_KEYEVENTF_KEYUP = 0x0002
_KEYEVENTF_UNICODE = 0x0004
_VK_TAB = 0x09
_VK_RETURN = 0x0D
_EM_REPLACESEL = 0x00C2
_SMTO_ABORTIFHUNG = 0x0002
_NOTEPAD_WINDOW_CLASS = "Notepad"
_NOTEPAD_EDITOR_CLASSES = ("RichEditD2DPT", "Edit")

_EnumWindowsProc = ctypes.WINFUNCTYPE(
    wintypes.BOOL,
    wintypes.HWND,
    wintypes.LPARAM,
)


class _MouseInput(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouse_data", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("extra_info", wintypes.WPARAM),
    ]


class _KeyboardInput(ctypes.Structure):
    _fields_ = [
        ("virtual_key", wintypes.WORD),
        ("scan_code", wintypes.WORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("extra_info", wintypes.WPARAM),
    ]


class _HardwareInput(ctypes.Structure):
    _fields_ = [
        ("message", wintypes.DWORD),
        ("parameter_low", wintypes.WORD),
        ("parameter_high", wintypes.WORD),
    ]


class _InputValue(ctypes.Union):
    _fields_ = [
        ("mouse", _MouseInput),
        ("keyboard", _KeyboardInput),
        ("hardware", _HardwareInput),
    ]


class _Input(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("value", _InputValue)]


class NotepadApi(Protocol):
    def foreground_window(self) -> int: ...

    def class_name(self, window: int) -> str: ...

    def find_visible_child(self, parent: int, class_name: str) -> int | None: ...

    def replace_selection(self, editor: int, text: str) -> None: ...


class DirectTextInserter(Protocol):
    def try_insert(self, text: str) -> bool: ...


class WindowsNotepadApi:
    """Localiza el editor activo de Bloc de notas y modifica su selección."""

    def __init__(self) -> None:
        self._user32 = ctypes.WinDLL("user32", use_last_error=True)
        self._user32.GetForegroundWindow.restype = wintypes.HWND
        self._user32.GetClassNameW.argtypes = (
            wintypes.HWND,
            wintypes.LPWSTR,
            ctypes.c_int,
        )
        self._user32.GetClassNameW.restype = ctypes.c_int
        self._user32.EnumChildWindows.argtypes = (
            wintypes.HWND,
            _EnumWindowsProc,
            wintypes.LPARAM,
        )
        self._user32.EnumChildWindows.restype = wintypes.BOOL
        self._user32.IsWindowVisible.argtypes = (wintypes.HWND,)
        self._user32.IsWindowVisible.restype = wintypes.BOOL
        self._user32.SendMessageTimeoutW.argtypes = (
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
            wintypes.UINT,
            wintypes.UINT,
            ctypes.POINTER(ctypes.c_size_t),
        )
        self._user32.SendMessageTimeoutW.restype = ctypes.c_ssize_t

    def foreground_window(self) -> int:
        return int(self._user32.GetForegroundWindow() or 0)

    def class_name(self, window: int) -> str:
        buffer = ctypes.create_unicode_buffer(256)
        self._user32.GetClassNameW(window, buffer, len(buffer))
        return buffer.value

    def find_visible_child(self, parent: int, class_name: str) -> int | None:
        found = 0

        @_EnumWindowsProc
        def visit(window: int, _: int) -> bool:
            nonlocal found
            if (
                self._user32.IsWindowVisible(window)
                and self.class_name(window) == class_name
            ):
                found = int(window)
                return False
            return True

        self._user32.EnumChildWindows(parent, visit, 0)
        return found or None

    def replace_selection(self, editor: int, text: str) -> None:
        buffer = ctypes.create_unicode_buffer(text)
        result = ctypes.c_size_t()
        address = ctypes.cast(buffer, ctypes.c_void_p).value or 0
        completed = self._user32.SendMessageTimeoutW(
            editor,
            _EM_REPLACESEL,
            1,
            address,
            _SMTO_ABORTIFHUNG,
            1000,
            ctypes.byref(result),
        )
        if not completed:
            error_code = ctypes.get_last_error()
            raise OSError(
                error_code,
                "Bloc de notas no respondió a la inserción directa.",
            )


class WindowsNotepadTextInserter:
    """Inserta directamente en RichEdit cuando Bloc de notas tiene el foco."""

    def __init__(self, api: NotepadApi | None = None) -> None:
        self._api = api or WindowsNotepadApi()

    def try_insert(self, text: str) -> bool:
        foreground = self._api.foreground_window()
        if (
            not foreground
            or self._api.class_name(foreground) != _NOTEPAD_WINDOW_CLASS
        ):
            return False

        editor = None
        for editor_class in _NOTEPAD_EDITOR_CLASSES:
            editor = self._api.find_visible_child(foreground, editor_class)
            if editor is not None:
                break
        if editor is None:
            raise OSError("No se encontró el editor activo de Bloc de notas.")

        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        self._api.replace_selection(editor, normalized.replace("\n", "\r\n"))
        return True


class WindowsInputSender:
    """Envía texto Unicode mediante la cola de entrada de Windows."""

    def __init__(self) -> None:
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        self._send_input = user32.SendInput
        self._send_input.argtypes = (
            wintypes.UINT,
            ctypes.POINTER(_Input),
            ctypes.c_int,
        )
        self._send_input.restype = wintypes.UINT

    def send_unicode(self, text: str) -> None:
        inputs: list[_Input] = []
        for code_unit in self._utf16_code_units(text):
            inputs.append(self._keyboard_input(scan_code=code_unit, unicode=True))
            inputs.append(
                self._keyboard_input(scan_code=code_unit, unicode=True, key_up=True)
            )
        self._send(inputs)

    def send_virtual_key(self, virtual_key: int) -> None:
        self._send(
            [
                self._keyboard_input(virtual_key=virtual_key),
                self._keyboard_input(virtual_key=virtual_key, key_up=True),
            ]
        )

    def _send(self, inputs: list[_Input]) -> None:
        if not inputs:
            return
        input_array = (_Input * len(inputs))(*inputs)
        inserted = self._send_input(
            len(input_array), input_array, ctypes.sizeof(_Input)
        )
        if inserted != len(input_array):
            error_code = ctypes.get_last_error()
            raise OSError(error_code, "Windows no completó la inyección de texto.")

    @staticmethod
    def _keyboard_input(
        virtual_key: int = 0,
        scan_code: int = 0,
        *,
        unicode: bool = False,
        key_up: bool = False,
    ) -> _Input:
        flags = 0
        if unicode:
            flags |= _KEYEVENTF_UNICODE
        if key_up:
            flags |= _KEYEVENTF_KEYUP
        return _Input(
            type=_INPUT_KEYBOARD,
            value=_InputValue(
                keyboard=_KeyboardInput(
                    virtual_key=virtual_key,
                    scan_code=scan_code,
                    flags=flags,
                    time=0,
                    extra_info=0,
                )
            ),
        )

    @staticmethod
    def _utf16_code_units(text: str) -> list[int]:
        encoded = text.encode("utf-16-le", errors="surrogatepass")
        return [
            encoded[index] | (encoded[index + 1] << 8)
            for index in range(0, len(encoded), 2)
        ]


class WindowsTextInjector:
    """Selecciona la estrategia de inserción compatible con la aplicación."""

    def __init__(
        self,
        sender: WindowsInputSender | None = None,
        direct_inserter: DirectTextInserter | None = None,
        inter_chunk_delay: float = 0.006,
    ) -> None:
        self._sender = sender or WindowsInputSender()
        self._direct_inserter = direct_inserter
        if sender is None and direct_inserter is None:
            self._direct_inserter = WindowsNotepadTextInserter()
        self._inter_chunk_delay = inter_chunk_delay

    def inject(self, text: str) -> None:
        if (
            self._direct_inserter is not None
            and self._direct_inserter.try_insert(text)
        ):
            return

        for character in text:
            if character in {"\n", "\t"}:
                virtual_key = _VK_RETURN if character == "\n" else _VK_TAB
                self._sender.send_virtual_key(virtual_key)
            else:
                self._sender.send_unicode(character)
            self._pause()

    def _pause(self) -> None:
        if self._inter_chunk_delay:
            sleep(self._inter_chunk_delay)
