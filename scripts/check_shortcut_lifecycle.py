"""Comprueba reservas y mensajes de atajos propios, sin capturar ni insertar texto."""

import argparse
import ctypes
from ctypes import wintypes
from pathlib import Path
import sys
from threading import Event


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from typeless.adapters.windows_hotkey import WindowsGlobalHotkey
from typeless.domain.shortcuts import HotkeyRegistrationError, Shortcut, ShortcutBinding


def check(cycles: int) -> int:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    post_message = user32.PostThreadMessageW
    post_message.argtypes = (wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    post_message.restype = wintypes.BOOL
    bindings = (
        ShortcutBinding("synthetic-a", Shortcut("F6")),
        ShortcutBinding("synthetic-b", Shortcut("F7")),
    )
    try:
        for _ in range(cycles):
            hotkey = WindowsGlobalHotkey(release_delay=0)
            activated: list[str] = []
            received, failed = Event(), Event()
            def record(identifier: str) -> None:
                activated.append(identifier)
                if len(activated) == 3:
                    received.set()
            try:
                hotkey.configure(bindings, lambda binding: record(binding.fragment_id))
                hotkey.start(lambda: record("f8"), failed.set)
                for identifier in (0x5459, 0x545A, 0x545B):
                    if not post_message(hotkey._thread_id, 0x0312, identifier, 0):
                        raise RuntimeError()
                if not received.wait(timeout=2) or failed.is_set():
                    raise RuntimeError()
                if activated != ["f8", "synthetic-a", "synthetic-b"]:
                    raise RuntimeError()
            finally:
                hotkey.stop()
        print(f"Ciclos nativos de atajos aprobados: {cycles}.")
        print("Solo mensajes dirigidos al propio servicio; no se capturó ni insertó texto.")
        return 0
    except HotkeyRegistrationError as error:
        print(f"No se pudo reservar {error.combination}.")
        print("No se pudo reservar una combinación. Cierra TypeLess y libera F8/Ctrl+Shift+F6/F7 antes de repetir.")
        return 2
    except Exception:
        print("Falló la comprobación nativa de atajos.")
        return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycles", type=int, default=10)
    arguments = parser.parse_args()
    if not 1 <= arguments.cycles <= 100:
        parser.error("--cycles debe estar entre 1 y 100")
    raise SystemExit(check(arguments.cycles))
