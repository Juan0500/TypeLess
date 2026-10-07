import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.domain import (
    CaptureMode,
    CaptureSession,
    EmptyCaptureError,
    InvalidTransitionError,
    SessionState,
)


class CaptureSessionTests(unittest.TestCase):
    def test_capture_starts_in_safe_mode_by_default(self) -> None:
        session = CaptureSession()

        session.start_capture()

        self.assertEqual(SessionState.CAPTURING_SAFE, session.state)
        self.assertTrue(session.is_capturing)

    def test_capture_normalizes_supported_text_operations(self) -> None:
        session = CaptureSession()
        session.start_capture()

        for character in "abc":
            session.record_character(character)
        session.record_backspace()
        session.record_tab()
        session.record_character("x")
        session.record_newline()

        self.assertEqual("ab\tx\n", session.stop_capture())
        self.assertEqual(SessionState.REVIEWING, session.state)

    def test_horizontal_movement_inserts_text_at_cursor_position(self) -> None:
        session = CaptureSession()
        session.start_capture()
        for character in "<div></div>":
            session.record_character(character)
        for _ in "></div>":
            session.move_cursor_left()

        for character in ' class="col-4"':
            session.record_character(character)

        self.assertEqual('<div class="col-4"></div>', session.stop_capture())

    def test_home_end_and_delete_follow_current_line(self) -> None:
        session = CaptureSession()
        session.start_capture()
        for character in "ab":
            session.record_character(character)
        session.record_newline()
        for character in "cd":
            session.record_character(character)

        session.move_cursor_home()
        session.record_delete()
        session.move_cursor_end()
        session.record_character("!")

        self.assertEqual("ab\nd!", session.stop_capture())

    def test_vertical_movement_inserts_text_on_previous_line(self) -> None:
        session = CaptureSession()
        session.start_capture()
        for character in "<html>":
            session.record_character(character)
        session.record_newline()
        session.record_newline()
        for character in "</html>":
            session.record_character(character)

        session.move_cursor_up()
        for character in "<title>Ejemplo de WEB</title>":
            session.record_character(character)

        self.assertEqual(
            "<html>\n<title>Ejemplo de WEB</title>\n</html>",
            session.stop_capture(),
        )

    def test_text_cannot_be_recorded_while_idle(self) -> None:
        session = CaptureSession()

        with self.assertRaises(InvalidTransitionError):
            session.record_character("a")

    def test_approval_returns_fragment_and_clears_volatile_buffer(self) -> None:
        session = CaptureSession()
        session.start_capture()
        session.record_character("x")
        session.stop_capture()

        fragment = session.approve_review()

        self.assertEqual("x", fragment)
        self.assertEqual(SessionState.IDLE, session.state)
        self.assertEqual("", session.text)

    def test_empty_fragment_cannot_be_approved(self) -> None:
        session = CaptureSession()
        session.start_capture()
        session.stop_capture()

        with self.assertRaises(EmptyCaptureError):
            session.approve_review()

        self.assertEqual(SessionState.REVIEWING, session.state)

    def test_cancel_discards_capture(self) -> None:
        session = CaptureSession()
        session.start_capture()
        session.record_character("x")

        session.cancel()

        self.assertEqual(SessionState.IDLE, session.state)
        self.assertEqual("", session.text)

    def test_total_control_is_scoped_to_one_capture(self) -> None:
        session = CaptureSession()
        session.start_capture(CaptureMode.TOTAL_CONTROL)
        self.assertEqual(SessionState.CAPTURING_TOTAL, session.state)
        session.record_character("x")
        session.stop_capture()
        session.approve_review()

        session.start_capture()

        self.assertEqual(SessionState.CAPTURING_SAFE, session.state)

    def test_injection_cannot_begin_during_capture(self) -> None:
        session = CaptureSession()
        session.start_capture()

        with self.assertRaises(InvalidTransitionError):
            session.begin_injection()

    def test_injection_has_an_explicit_state(self) -> None:
        session = CaptureSession()

        session.begin_injection()
        self.assertEqual(SessionState.INJECTING, session.state)
        session.finish_injection()

        self.assertEqual(SessionState.IDLE, session.state)

    def test_error_discards_buffer_and_can_be_reset(self) -> None:
        session = CaptureSession()
        session.start_capture()
        session.record_character("x")

        session.fail()

        self.assertEqual(SessionState.ERROR, session.state)
        self.assertEqual("", session.text)
        session.reset_error()
        self.assertEqual(SessionState.IDLE, session.state)


if __name__ == "__main__":
    unittest.main()

