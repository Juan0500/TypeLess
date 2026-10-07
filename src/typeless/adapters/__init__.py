"""Integraciones de TypeLess con bibliotecas y sistema operativo."""

from typeless.adapters.pynput_keyboard import (
    PynputGlobalHotkey,
    PynputKeyboardCapture,
)
from typeless.adapters.windows_text import WindowsTextInjector

__all__ = [
    "PynputGlobalHotkey",
    "PynputKeyboardCapture",
    "WindowsTextInjector",
]

