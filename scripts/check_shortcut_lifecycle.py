"""Comprueba reservas y mensajes de atajos propios, sin capturar ni insertar texto."""

import argparse
import ctypes
from ctypes import wintypes
from pathlib import Path
import sys
from threading import Event, Thread


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from typeless.adapters.windows_hotkey import WindowsGlobalHotkey, WindowsHotkeyApi, shortcut_virtual_key
from typeless.domain.shortcuts import HotkeyRegistrationError, Shortcut, ShortcutBinding


def check_partial_conflict() -> None:
    ready, release = Event(), Event()
    held: list[bool] = []
    def reserve() -> None:
        api = WindowsHotkeyApi()
        registered = False
        try:
            registered = api.register_hotkey(0x545A, 0x4006, 0x76)
            held.append(registered)
            ready.set()
            if registered:
                release.wait(timeout=5)
        finally:
            if registered:
                api.unregister_hotkey(0x545A)
            ready.set()
    owner = Thread(target=reserve, name="typeless-verification-reservation", daemon=True)
    owner.start()
    probe = WindowsGlobalHotkey(release_delay=0)
    try:
        if not ready.wait(timeout=2) or held != [True]:
            raise HotkeyRegistrationError("Ctrl+Shift+F7")
        probe.configure((
            ShortcutBinding("synthetic-a", Shortcut("F6")),
            ShortcutBinding("synthetic-b", Shortcut("F7")),
        ), lambda binding: None)
        try:
            probe.start(lambda: None, lambda: None)
        except HotkeyRegistrationError as error:
            if error.combination != "Ctrl+Shift+F7":
                raise
        else:
            raise RuntimeError()
        probe.stop()
        probe.configure((ShortcutBinding("synthetic-a", Shortcut("F6")),), lambda binding: None)
        probe.start(lambda: None, lambda: None)
    finally:
        try:
            probe.stop()
        finally:
            release.set()
            owner.join(timeout=2)
    if owner.is_alive():
        raise RuntimeError()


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
        check_partial_conflict()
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
        print("Conflicto parcial y recuperación del registro nativo aprobados.")
        print("Solo mensajes dirigidos al propio servicio; no se capturó ni insertó texto.")
        return 0
    except HotkeyRegistrationError as error:
        print(f"No se pudo reservar {error.combination}.")
        print("No se pudo reservar una combinación. Cierra TypeLess y libera F8/Ctrl+Shift+F6/F7 antes de repetir.")
        return 2
    except Exception:
        print("Falló la comprobación nativa de atajos.")
        return 1


def hold_shortcut(combination: str, seconds: int) -> int:
    binding = ShortcutBinding("verification", Shortcut.parse(combination))
    api = WindowsHotkeyApi()
    if not api.register_hotkey(0x545A, 0x4006, shortcut_virtual_key(binding)):
        print("No se pudo reservar la combinación de prueba.")
        return 2
    try:
        print(f"Reserva temporal: {binding.shortcut}, durante {seconds} segundos. Ctrl+C libera antes.", flush=True)
        Event().wait(timeout=seconds)
    except KeyboardInterrupt:
        pass
    finally:
        api.unregister_hotkey(0x545A)
    print("Combinación de prueba liberada.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycles", type=int, default=10)
    parser.add_argument("--hold-shortcut", help="Reserva una combinación para ensayar un conflicto controlado.")
    parser.add_argument("--seconds", type=int, default=30)
    arguments = parser.parse_args()
    if not 1 <= arguments.cycles <= 100:
        parser.error("--cycles debe estar entre 1 y 100")
    if not 1 <= arguments.seconds <= 60:
        parser.error("--seconds debe estar entre 1 y 60")
    if arguments.hold_shortcut:
        try:
            raise SystemExit(hold_shortcut(arguments.hold_shortcut, arguments.seconds))
        except ValueError:
            parser.error("Se requiere Ctrl+Shift y una letra, un número o F1 a F11.")
    else:
        raise SystemExit(check(arguments.cycles))
