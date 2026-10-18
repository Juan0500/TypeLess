import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.application import TypeLessApplication
from typeless.domain import (
    CaptureMode,
    CaptureSession,
    InputEvent,
    InputKind,
    SessionState,
)


class FakeCapture:
    def __init__(self) -> None:
        self.active = False
        self.on_event = None
        self.on_error = None

    def start(self, on_event, on_error) -> None:
        self.active = True
        self.on_event = on_event
        self.on_error = on_error

    def stop(self) -> None:
        self.active = False

    def emit(self, event: InputEvent) -> None:
        if self.on_event is not None:
            self.on_event(event)


class FakeInjector:
    def __init__(self) -> None:
        self.injected: list[str] = []

    def inject(self, text: str) -> None:
        self.injected.append(text)


class FakeHotkey:
    shortcut = "F8"

    def __init__(self) -> None:
        self.on_activate = None
        self.active = False
        self.bindings = ()
        self.on_shortcut = None

    def configure(self, bindings, on_shortcut) -> None:
        self.bindings = bindings
        self.on_shortcut = on_shortcut

    def start(self, on_activate, on_error) -> None:
        self.on_activate = on_activate
        self.active = True

    def stop(self) -> None:
        self.active = False

    def trigger(self) -> None:
        if self.on_activate is not None:
            self.on_activate()


class TypeLessApplicationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.capture = FakeCapture()
        self.injector = FakeInjector()
        self.hotkey = FakeHotkey()
        self.application = TypeLessApplication(
            CaptureSession(), self.capture, self.injector, self.hotkey
        )

    def test_capture_event_updates_review_text(self) -> None:
        self.application.start_capture()
        self.capture.emit(InputEvent.character("a"))
        self.capture.emit(InputEvent.character("b"))

        self.application.stop_capture()

        self.assertEqual(SessionState.REVIEWING, self.application.snapshot.state)
        self.assertEqual("ab", self.application.snapshot.current_text)

    def test_cursor_events_reconstruct_edited_text(self) -> None:
        self.application.start_capture()
        self.capture.emit(InputEvent.character("a"))
        self.capture.emit(InputEvent.character("c"))
        self.capture.emit(InputEvent(InputKind.CURSOR_LEFT))
        self.capture.emit(InputEvent.character("b"))

        self.application.stop_capture()

        self.assertEqual("abc", self.application.snapshot.current_text)

    def test_vertical_cursor_events_reconstruct_edited_lines(self) -> None:
        self.application.start_capture()
        for character in "a":
            self.capture.emit(InputEvent.character(character))
        self.capture.emit(InputEvent(InputKind.NEWLINE))
        self.capture.emit(InputEvent(InputKind.NEWLINE))
        self.capture.emit(InputEvent.character("c"))
        self.capture.emit(InputEvent(InputKind.CURSOR_UP))
        self.capture.emit(InputEvent.character("b"))

        self.application.stop_capture()

        self.assertEqual("a\nb\nc", self.application.snapshot.current_text)

    def test_reviewed_text_is_kept_in_memory(self) -> None:
        self.application.start_capture()
        self.capture.emit(InputEvent.character("a"))
        self.application.stop_capture()

        self.application.approve_review("texto editado")

        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertTrue(self.application.snapshot.fragment_available)

    def test_global_hotkey_injects_approved_fragment(self) -> None:
        self.application.start_services()
        self.application.start_capture()
        self.capture.emit(InputEvent.character("x"))
        self.application.stop_capture()
        self.application.approve_review("fragmento")

        self.hotkey.trigger()

        self.assertEqual(["fragmento"], self.injector.injected)
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)

    def test_hotkey_is_ignored_without_fragment(self) -> None:
        self.application.start_services()

        self.hotkey.trigger()

        self.assertEqual([], self.injector.injected)

    def test_hotkey_is_ignored_during_capture(self) -> None:
        self.application.start_services()
        self.application.start_capture()

        self.hotkey.trigger()

        self.assertEqual([], self.injector.injected)
        self.assertEqual(SessionState.CAPTURING_SAFE, self.application.snapshot.state)

    def test_cancel_stops_capture_and_discards_text(self) -> None:
        self.application.start_capture(CaptureMode.TOTAL_CONTROL)
        self.capture.emit(InputEvent.character("x"))

        self.application.cancel()

        self.assertFalse(self.capture.active)
        self.assertEqual("", self.application.snapshot.current_text)
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)


if __name__ == "__main__":
    unittest.main()
