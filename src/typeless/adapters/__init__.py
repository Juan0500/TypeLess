"""Integraciones de TypeLess con bibliotecas y sistema operativo."""

from typeless.adapters.pynput_keyboard import PynputKeyboardCapture
from typeless.adapters.windows_hotkey import WindowsGlobalHotkey
from typeless.adapters.windows_text import WindowsTextInjector

__all__ = [
    "PynputKeyboardCapture",
    "WindowsGlobalHotkey",
    "WindowsTextInjector",
]

