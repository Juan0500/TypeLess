"""Inyección exacta de texto mediante la API nativa de Windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from time import sleep


_INPUT_KEYBOARD = 1
_KEYEVENTF_KEYUP = 0x0002
_KEYEVENTF_UNICODE = 0x0004
_VK_TAB = 0x09
_VK_RETURN = 0x0D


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


class WindowsInputSender:
    """Envía eventos Unicode sin depender de la distribución del teclado."""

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
    """Inserta texto Unicode exacto y teclas de control en bloques ordenados."""

    def __init__(
        self,
        sender: WindowsInputSender | None = None,
        chunk_size: int = 64,
        inter_chunk_delay: float = 0.004,
    ) -> None:
        if chunk_size < 1:
            raise ValueError("El tamaño de bloque debe ser positivo.")
        self._sender = sender or WindowsInputSender()
        self._chunk_size = chunk_size
        self._inter_chunk_delay = inter_chunk_delay

    def inject(self, text: str) -> None:
        chunk: list[str] = []
        for character in text:
            if character not in {"\n", "\t"}:
                chunk.append(character)
                if len(chunk) >= self._chunk_size:
                    self._send_chunk(chunk)
                continue

            self._send_chunk(chunk)
            virtual_key = _VK_RETURN if character == "\n" else _VK_TAB
            self._sender.send_virtual_key(virtual_key)
            self._pause()

        self._send_chunk(chunk)

    def _send_chunk(self, chunk: list[str]) -> None:
        if not chunk:
            return
        self._sender.send_unicode("".join(chunk))
        chunk.clear()
        self._pause()

    def _pause(self) -> None:
        if self._inter_chunk_delay:
            sleep(self._inter_chunk_delay)
