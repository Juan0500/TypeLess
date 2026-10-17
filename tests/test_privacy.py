import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.application import TypeLessApplication
from typeless.domain import CaptureSession, InputEvent, SessionState


PRIVATE_MARKER = "MARCADOR_PRIVADO_T08_9F4C"


class ControlledCapture:
    def __init__(self) -> None:
        self.on_event = None
        self.on_error = None

    def start(self, on_event, on_error) -> None:
        self.on_event = on_event
        self.on_error = on_error

    def stop(self) -> None:
        return None

    def emit_text(self, text: str) -> None:
        for character in text:
            self.on_event(InputEvent.character(character))

    def fail(self) -> None:
        self.on_error()


class FailingInjector:
    def inject(self, text: str) -> None:
        raise RuntimeError(f"Fallo interno con {text}")


class PassiveHotkey:
    shortcut = "F8"

    def start(self, on_activate, on_error) -> None:
        return None

    def stop(self) -> None:
        return None


class PrivacyBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.capture = ControlledCapture()
        self.application = TypeLessApplication(
            CaptureSession(),
            self.capture,
            FailingInjector(),
            PassiveHotkey(),
        )

    def test_injection_failure_does_not_expose_fragment(self) -> None:
        self.application.start_capture()
        self.capture.emit_text(PRIVATE_MARKER)
        self.application.stop_capture()
        self.application.approve_review(PRIVATE_MARKER)

        standard_output = io.StringIO()
        standard_error = io.StringIO()
        with redirect_stdout(standard_output), redirect_stderr(standard_error):
            self.application.request_injection()

        snapshot = self.application.snapshot
        observable_text = "\n".join(
            (
                snapshot.current_text,
                snapshot.error_message or "",
                standard_output.getvalue(),
                standard_error.getvalue(),
            )
        )
        self.assertEqual(SessionState.ERROR, snapshot.state)
        self.assertEqual(
            "No fue posible insertar el fragmento en la aplicación activa.",
            snapshot.error_message,
        )
        self.assertNotIn(PRIVATE_MARKER, observable_text)

    def test_capture_failure_discards_buffer_without_exposing_it(self) -> None:
        self.application.start_capture()
        self.capture.emit_text(PRIVATE_MARKER)

        standard_output = io.StringIO()
        standard_error = io.StringIO()
        with redirect_stdout(standard_output), redirect_stderr(standard_error):
            self.capture.fail()

        snapshot = self.application.snapshot
        observable_text = "\n".join(
            (
                snapshot.current_text,
                snapshot.error_message or "",
                standard_output.getvalue(),
                standard_error.getvalue(),
            )
        )
        self.assertEqual(SessionState.ERROR, snapshot.state)
        self.assertEqual(
            "La captura se interrumpió de forma inesperada.",
            snapshot.error_message,
        )
        self.assertNotIn(PRIVATE_MARKER, observable_text)


if __name__ == "__main__":
    unittest.main()
