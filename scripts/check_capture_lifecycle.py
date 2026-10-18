"""Verifica arranque y detención nativos sin guardar entradas del teclado."""

import argparse
from pathlib import Path
import sys
from threading import Event


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from typeless.adapters.pynput_keyboard import PynputKeyboardCapture


def check(cycles: int) -> int:
    capture = PynputKeyboardCapture()
    failed = Event()
    try:
        for _ in range(cycles):
            capture.start(lambda event: None, failed.set)
            capture.stop()
            if failed.is_set():
                raise RuntimeError()
        print(f"Ciclos nativos aprobados: {cycles}. No se guardaron entradas.")
        return 0
    except Exception:
        print("Falló la verificación del ciclo de captura.")
        return 1
    finally:
        try:
            capture.stop()
        except Exception:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycles", type=int, default=10)
    arguments = parser.parse_args()
    if not 1 <= arguments.cycles <= 1000:
        parser.error("--cycles debe estar entre 1 y 1000")
    raise SystemExit(check(arguments.cycles))
