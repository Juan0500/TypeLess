from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication, QMessageBox

from tests.test_application import FakeCapture, FakeHotkey, FakeInjector
from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.application import TypeLessApplication
from typeless.application.library import FragmentLibrary
from typeless.domain import CaptureSession
from typeless.ui import MainWindow
from typeless.ui.fragment_dialog import FragmentDialog


class LibraryUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.qt_application = QApplication.instance() or QApplication(["tests", "-platform", "offscreen"])

    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.library = FragmentLibrary(SqliteFragmentRepository(
            Path(self.directory.name) / "fragments.sqlite3", WindowsDataProtector()
        ))
        self.application = TypeLessApplication(
            CaptureSession(), FakeCapture(), FakeInjector(), FakeHotkey(), self.library,
        )
        self.window = MainWindow(self.application)
        self.application.start_services()
        self.addCleanup(self.window.close)

    def capture_review(self, text: str, title: str = "Ejemplo") -> None:
        self.window._start_button.click()
        self.window._stop_button.click()
        self.window._review_editor.setPlainText(text)
        self.window._title_editor.setText(title)
        self.window._approve_button.click()
        self.qt_application.processEvents()

    def test_save_appears_in_library_and_can_be_previewed(self) -> None:
        self.capture_review("<h1>Hola</h1>")
        self.assertEqual(1, self.window._library_list.count())
        self.window._tabs.setCurrentIndex(1)
        self.assertEqual("<h1>Hola</h1>", self.window._library_preview.toPlainText())
        self.assertTrue(self.window._edit_button.isEnabled())

    def test_rejected_capture_clears_review_and_shows_only_category(self) -> None:
        self.capture_review("password='dato_sintetico'")
        self.assertEqual("", self.window._review_editor.toPlainText())
        self.assertEqual(0, self.window._library_list.count())
        self.assertIn("credencial asignada", self.window._notice_label.text())
        self.assertNotIn("dato_sintetico", self.window._notice_label.text())

    def test_delete_clears_selection_and_preview(self) -> None:
        self.capture_review("contenido")
        self.window._tabs.setCurrentIndex(1)
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
            self.window._delete_button.click()
        self.assertEqual(0, self.window._library_list.count())
        self.assertEqual("", self.window._library_preview.toPlainText())
        self.assertFalse(self.window._delete_button.isEnabled())

    def test_edit_dialog_saves_changes_and_returns_to_safe_default(self) -> None:
        self.capture_review("original")
        identifier = self.application.snapshot.selected_fragment_id
        dialog = FragmentDialog(self.application, self.library.get(identifier), self.window)
        self.addCleanup(dialog.close)
        dialog._editor.setPlainText("editado")
        dialog._save.click()
        self.assertEqual("editado", self.library.get(identifier).text)
        reopened = FragmentDialog(self.application, self.library.get(identifier), self.window)
        self.addCleanup(reopened.close)
        self.assertFalse(reopened._total.isChecked())

    def test_older_snapshot_cannot_restore_discarded_review(self) -> None:
        self.application.start_capture()
        self.application.stop_capture()
        old_snapshot = self.application.snapshot
        self.application.cancel()
        self.window._apply_snapshot(old_snapshot)
        self.assertEqual("Estado: Inactivo", self.window._state_label.text())
        self.assertFalse(self.window._approve_button.isEnabled())

    def test_dialog_handles_state_change_before_save(self) -> None:
        self.capture_review("original")
        identifier = self.application.snapshot.selected_fragment_id
        dialog = FragmentDialog(self.application, self.library.get(identifier), self.window)
        self.addCleanup(dialog.close)
        self.application._handle_hotkey_error()
        dialog._save.click()
        self.assertEqual("original", self.library.get(identifier).text)
        self.assertIn("inactivo", dialog._feedback.text())

    def test_close_failure_leaves_window_in_controlled_shutdown(self) -> None:
        original_stop = self.application._hotkey.stop
        self.application._hotkey.stop = lambda: (_ for _ in ()).throw(RuntimeError("fallo sintético"))
        try:
            self.assertFalse(self.window.close())
            self.assertFalse(self.window._start_button.isEnabled())
            self.assertFalse(self.window._recover_button.isEnabled())
        finally:
            self.application._hotkey.stop = original_stop
        self.assertTrue(self.window.close())

    def test_cancelled_delete_preserves_fragment(self) -> None:
        self.capture_review("contenido")
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.No):
            self.window._delete_button.click()
        self.assertEqual(1, len(self.library.summaries()))


if __name__ == "__main__":
    unittest.main()
