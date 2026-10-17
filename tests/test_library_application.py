from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tests.test_application import FakeCapture, FakeHotkey, FakeInjector
from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.application import TypeLessApplication
from typeless.application.library import FragmentLibrary
from typeless.domain import CaptureMode, CaptureSession, SessionState


class LibraryApplicationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.library = FragmentLibrary(SqliteFragmentRepository(
            Path(self.directory.name) / "fragments.sqlite3", WindowsDataProtector()
        ))
        self.injector = FakeInjector()
        self.application = self.create_application()

    def create_application(self) -> TypeLessApplication:
        application = TypeLessApplication(
            CaptureSession(), FakeCapture(), self.injector, FakeHotkey(), self.library
        )
        application.start_services()
        return application

    def save_capture(self, text: str, mode: CaptureMode = CaptureMode.SAFE) -> None:
        self.application.start_capture(mode)
        self.application.stop_capture()
        self.application.approve_review(text, "Ejemplo")

    def test_saved_fragment_can_be_selected_and_injected_after_restart(self) -> None:
        self.save_capture("<h1>Hola</h1>\n")
        identifier = self.application.snapshot.selected_fragment_id
        restarted = self.create_application()

        self.assertFalse(restarted.snapshot.fragment_available)
        self.assertEqual(1, len(restarted.snapshot.fragments))
        restarted.select_fragment(identifier)
        restarted.request_injection()

        self.assertEqual(["<h1>Hola</h1>\n"], self.injector.injected)
        self.assertEqual(SessionState.IDLE, restarted.snapshot.state)

    def test_safe_rejection_discards_whole_review_and_does_not_save(self) -> None:
        self.save_capture("password='dato_sintetico'")

        snapshot = self.application.snapshot
        self.assertEqual(SessionState.IDLE, snapshot.state)
        self.assertEqual("", snapshot.current_text)
        self.assertEqual((), snapshot.fragments)
        self.assertFalse(snapshot.fragment_available)
        self.assertNotIn("dato_sintetico", snapshot.notice_message)

    def test_total_control_is_retained_in_review_then_resets(self) -> None:
        self.application.start_capture(CaptureMode.TOTAL_CONTROL)
        self.application.stop_capture()
        self.assertEqual(CaptureMode.TOTAL_CONTROL, self.application.snapshot.review_mode)

        self.application.approve_review("password='ejemplo'", "Total")

        self.assertEqual(1, len(self.application.snapshot.fragments))
        self.assertEqual(CaptureMode.SAFE, self.application.snapshot.review_mode)
        self.application.start_capture()
        self.assertEqual(CaptureMode.SAFE, self.application.snapshot.review_mode)
        self.application.cancel()

    def test_edit_is_filtered_and_delete_disables_insertion(self) -> None:
        self.save_capture("original")
        identifier = self.application.snapshot.selected_fragment_id

        self.assertFalse(self.application.update_fragment(identifier, "Cambio", "secret='ejemplo'"))
        self.assertEqual("original", self.application.read_fragment(identifier).text)
        self.assertTrue(self.application.update_fragment(identifier, "Cambio", "editado"))
        self.application.request_injection()
        self.assertEqual(["editado"], self.injector.injected)
        self.application.delete_fragment(identifier)
        self.application.request_injection()
        self.assertEqual(["editado"], self.injector.injected)
        self.assertFalse(self.application.snapshot.fragment_available)


if __name__ == "__main__":
    unittest.main()
