from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from tests.test_application import FakeCapture, FakeHotkey, FakeInjector
from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.application import TypeLessApplication
from typeless.application.library import FragmentLibrary
from typeless.domain import CaptureSession, InvalidTransitionError
from typeless.domain.shortcuts import HotkeyRegistrationError, Shortcut
from typeless.ui import MainWindow
from typeless.ui.shortcut_dialog import ShortcutDialog


class ShortcutUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.qt_application = QApplication.instance() or QApplication(["tests", "-platform", "offscreen"])

    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.library = FragmentLibrary(SqliteFragmentRepository(
            Path(self.directory.name) / "fragments.sqlite3", WindowsDataProtector(),
        ))
        self.first = self.library.save("Uno", "primero")
        self.second = self.library.save("Dos", "segundo")
        self.injector = FakeInjector()
        self.hotkey = FakeHotkey()
        self.application = TypeLessApplication(CaptureSession(), FakeCapture(), self.injector, self.hotkey, self.library)
        self.window = MainWindow(self.application)
        self.addCleanup(self.window.close)
        self.application.start_services()
        self.application.select_fragment(self.first.summary.identifier)

    def dialog(self, fragment=None) -> ShortcutDialog:
        summary = self.library.get((fragment or self.first).summary.identifier).summary
        dialog = ShortcutDialog(self.application, summary, self.window)
        self.addCleanup(dialog.close)
        return dialog

    def test_assign_modify_remove_and_show_canonical_combination(self) -> None:
        dialog = self.dialog()
        dialog._combination.setText("shift+control+f6")
        dialog._save.click()
        self.assertEqual(Shortcut("F6"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertIn("Ctrl+Shift+F6", self.window._library_list.currentItem().text())
        reopened = self.dialog()
        self.assertEqual("Ctrl+Shift+F6", reopened._combination.text())
        reopened._combination.setText("Ctrl+Shift+F7")
        reopened._save.click()
        removing = self.dialog()
        removing._remove.click()
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertIn("Sin atajo propio", self.window._library_list.currentItem().text())

    def test_invalid_reserved_combination_remains_open_without_writing(self) -> None:
        dialog = self.dialog()
        dialog._combination.setText("Win+L")
        dialog._save.click()
        self.assertEqual(0, dialog.result())
        self.assertIn("Ctrl+Shift", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)

    def test_duplicate_explains_rejection_and_preserves_other_binding(self) -> None:
        self.application.assign_shortcut(self.first.summary.identifier, "Ctrl+Shift+K")
        dialog = self.dialog(self.second)
        dialog._combination.setText("Ctrl+Shift+K")
        dialog._save.click()
        self.assertIn("otro fragmento", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.second.summary.identifier).summary.shortcut)

    def test_cancel_does_not_change_association(self) -> None:
        dialog = self.dialog()
        dialog._combination.setText("Ctrl+Shift+K")
        dialog.reject()
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)

    def test_external_conflict_is_reported_without_persisting(self) -> None:
        original_start = self.hotkey.start
        def start(on_activate, on_error):
            if any(binding.shortcut == Shortcut("K") for binding in self.hotkey.bindings):
                raise HotkeyRegistrationError("Ctrl+Shift+K")
            original_start(on_activate, on_error)
        self.hotkey.start = start
        dialog = self.dialog()
        dialog._combination.setText("Ctrl+Shift+K")
        dialog._save.click()
        self.assertIn("No se guardó", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertTrue(self.hotkey.active)

    def test_main_window_suspends_shortcuts_during_assignment_dialog(self) -> None:
        def execute(dialog):
            self.application.request_injection()
            return 0
        with patch.object(ShortcutDialog, "exec", execute):
            self.window._shortcut_button.click()
        self.assertEqual([], self.injector.injected)

    def test_shortcut_controls_disabled_during_capture_and_shutdown(self) -> None:
        self.assertTrue(self.window._shortcut_button.isEnabled())
        self.application.start_capture()
        self.assertFalse(self.window._shortcut_button.isEnabled())
        self.application.shutdown()
        self.assertFalse(self.window._shortcut_button.isEnabled())

    def test_dialog_handles_state_change_before_saving(self) -> None:
        dialog = self.dialog()
        self.application._handle_hotkey_error()
        dialog._combination.setText("Ctrl+Shift+K")
        dialog._save.click()
        self.assertIn("inactivo", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)

    def test_preview_contains_transition_race_without_escaping_qt_slot(self) -> None:
        with patch.object(self.application, "read_fragment", side_effect=InvalidTransitionError("estado sintético")):
            self.window._show_selected_preview()
        self.assertEqual("", self.window._library_preview.toPlainText())


if __name__ == "__main__":
    unittest.main()
