"""Inyección exacta de texto mediante la API nativa de Windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass
from time import sleep
from typing import Protocol


_INPUT_KEYBOARD = 1
_KEYEVENTF_KEYUP = 0x0002
_KEYEVENTF_UNICODE = 0x0004
_VK_SHIFT = 0x10
_VK_CONTROL = 0x11
_VK_MENU = 0x12
_VK_CAPITAL = 0x14
_VK_TAB = 0x09
_VK_RETURN = 0x0D

_SHIFT_STATE_SHIFT = 0x01
_SHIFT_STATE_CONTROL = 0x02
_SHIFT_STATE_ALT = 0x04
_SUPPORTED_SHIFT_STATE = (
    _SHIFT_STATE_SHIFT | _SHIFT_STATE_CONTROL | _SHIFT_STATE_ALT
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


@dataclass(frozen=True, slots=True)
class CharacterMapping:
    virtual_key: int
    shift_state: int


class KeyboardInputApi(Protocol):
    def map_character(self, character: str) -> CharacterMapping | None: ...

    def caps_lock_active(self) -> bool: ...

    def send(self, inputs: list[_Input]) -> None: ...


class WindowsKeyboardInputApi:
    """Acceso mínimo a la entrada y la distribución activa de Windows."""

    def __init__(self) -> None:
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        self._user32 = user32
        self._send_input = self._user32.SendInput
        self._send_input.argtypes = (
            wintypes.UINT,
            ctypes.POINTER(_Input),
            ctypes.c_int,
        )
        self._send_input.restype = wintypes.UINT
        self._user32.GetForegroundWindow.restype = wintypes.HWND
        self._user32.GetWindowThreadProcessId.argtypes = (
            wintypes.HWND,
            ctypes.POINTER(wintypes.DWORD),
        )
        self._user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        self._user32.GetKeyboardLayout.argtypes = (wintypes.DWORD,)
        self._user32.GetKeyboardLayout.restype = wintypes.HKL
        self._user32.VkKeyScanExW.argtypes = (wintypes.WCHAR, wintypes.HKL)
        self._user32.VkKeyScanExW.restype = ctypes.c_short
        self._user32.GetKeyState.argtypes = (ctypes.c_int,)
        self._user32.GetKeyState.restype = ctypes.c_short

    def map_character(self, character: str) -> CharacterMapping | None:
        foreground = self._user32.GetForegroundWindow()
        thread_id = self._user32.GetWindowThreadProcessId(foreground, None)
        layout = self._user32.GetKeyboardLayout(thread_id)
        result = int(self._user32.VkKeyScanExW(character, layout))
        if result == -1:
            return None
        return CharacterMapping(
            virtual_key=result & 0xFF,
            shift_state=(result >> 8) & 0xFF,
        )

    def caps_lock_active(self) -> bool:
        return bool(self._user32.GetKeyState(_VK_CAPITAL) & 0x0001)

    def send(self, inputs: list[_Input]) -> None:
        if not inputs:
            return
        input_array = (_Input * len(inputs))(*inputs)
        inserted = self._send_input(
            len(input_array), input_array, ctypes.sizeof(_Input)
        )
        if inserted != len(input_array):
            error_code = ctypes.get_last_error()
            raise OSError(error_code, "Windows no completó la inyección de texto.")


class WindowsInputSender:
    """Envía pulsaciones compatibles con la distribución activa."""

    def __init__(self, api: KeyboardInputApi | None = None) -> None:
        self._api = api or WindowsKeyboardInputApi()

    def send_character(self, character: str) -> None:
        if ord(character) > 0xFFFF:
            self.send_unicode(character)
            return
        mapping = self._api.map_character(character)
        if mapping is None or mapping.shift_state & ~_SUPPORTED_SHIFT_STATE:
            self.send_unicode(character)
            return

        shift_state = mapping.shift_state
        if (
            self._api.caps_lock_active()
            and character.isascii()
            and character.isalpha()
        ):
            shift_state ^= _SHIFT_STATE_SHIFT

        inputs: list[_Input] = []
        modifiers = (
            (_SHIFT_STATE_SHIFT, _VK_SHIFT),
            (_SHIFT_STATE_CONTROL, _VK_CONTROL),
            (_SHIFT_STATE_ALT, _VK_MENU),
        )
        for flag, virtual_key in modifiers:
            if shift_state & flag:
                inputs.append(self._keyboard_input(virtual_key=virtual_key))

        inputs.append(self._keyboard_input(virtual_key=mapping.virtual_key))
        inputs.append(
            self._keyboard_input(virtual_key=mapping.virtual_key, key_up=True)
        )

        for flag, virtual_key in reversed(modifiers):
            if shift_state & flag:
                inputs.append(
                    self._keyboard_input(virtual_key=virtual_key, key_up=True)
                )
        self._send(inputs)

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
        self._api.send(inputs)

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
    """Inserta texto como pulsaciones y usa Unicode solo como respaldo."""

    def __init__(
        self,
        sender: WindowsInputSender | None = None,
        inter_chunk_delay: float = 0.006,
    ) -> None:
        self._sender = sender or WindowsInputSender()
        self._inter_chunk_delay = inter_chunk_delay

    def inject(self, text: str) -> None:
        for character in text:
            if character in {"\n", "\t"}:
                virtual_key = _VK_RETURN if character == "\n" else _VK_TAB
                self._sender.send_virtual_key(virtual_key)
            else:
                self._sender.send_character(character)
            self._pause()

    def _pause(self) -> None:
        if self._inter_chunk_delay:
            sleep(self._inter_chunk_delay)
