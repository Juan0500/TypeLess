from __future__ import annotations

import argparse
from math import ceil
from pathlib import Path
from statistics import median
import sys
from time import perf_counter


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from PySide6.QtWidgets import QApplication

from typeless.adapters import PynputKeyboardCapture
from typeless.application import TypeLessApplication
from typeless.domain import CaptureSession
from typeless.ui import MainWindow


class UnusedInjector:
    def inject(self, text: str) -> None:
        raise RuntimeError("La medición no ejecuta inserciones.")


class UnusedHotkey:
    shortcut = "F8"

    def start(self, on_activate, on_error) -> None:
        return None

    def stop(self) -> None:
        return None


def percentile_95(values: list[float]) -> float:
    ordered = sorted(values)
    index = max(0, ceil(len(ordered) * 0.95) - 1)
    return ordered[index]


def summarize(label: str, values: list[float]) -> None:
    print(
        f"{label}: min={min(values):.3f} ms, "
        f"mediana={median(values):.3f} ms, "
        f"p95={percentile_95(values):.3f} ms, "
        f"max={max(values):.3f} ms"
    )


def measure(iterations: int) -> int:
    qt_application = QApplication.instance() or QApplication([])
    application = TypeLessApplication(
        session=CaptureSession(),
        capture=PynputKeyboardCapture(),
        injector=UnusedInjector(),
        hotkey=UnusedHotkey(),
    )
    window = MainWindow(application)

    start_samples: list[float] = []
    stop_samples: list[float] = []

    for cycle in range(iterations + 1):
        started_at = perf_counter()
        window._start_button.click()
        qt_application.processEvents()
        start_elapsed = (perf_counter() - started_at) * 1000
        if window._state_label.text() != "Estado: Capturando":
            raise RuntimeError("La interfaz no reflejó el inicio de captura.")

        stopped_at = perf_counter()
        window._stop_button.click()
        qt_application.processEvents()
        stop_elapsed = (perf_counter() - stopped_at) * 1000
        if window._state_label.text() != "Estado: Revisando":
            raise RuntimeError("La interfaz no reflejó la detención de captura.")

        window._cancel_button.click()
        qt_application.processEvents()
        if cycle > 0:
            start_samples.append(start_elapsed)
            stop_samples.append(stop_elapsed)

    window.close()
    summarize("Inicio visible", start_samples)
    summarize("Detención visible", stop_samples)

    maximum = max((*start_samples, *stop_samples))
    print(f"Límite provisional: 1000.000 ms; máximo observado: {maximum:.3f} ms")
    return 0 if maximum <= 1000 else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mide el cambio visible al iniciar y detener la captura."
    )
    parser.add_argument("--iterations", type=int, default=20)
    arguments = parser.parse_args()
    if arguments.iterations < 1:
        parser.error("--iterations debe ser mayor que cero")
    return measure(arguments.iterations)


if __name__ == "__main__":
    raise SystemExit(main())
