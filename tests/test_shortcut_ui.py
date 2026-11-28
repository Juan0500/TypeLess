from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QKeySequenceEdit

from tests.test_application import FakeCapture, FakeHotkey, FakeInjector
from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.application import TypeLessApplication
from typeless.application.library import FragmentLibrary
from typeless.domain import CaptureSession, InvalidTransitionError
from typeless.domain.shortcuts import HotkeyRegistrationError, Shortcut, ShortcutValidationError
from typeless.ui import MainWindow
from typeless.ui.shortcut_dialog import (
    ShortcutDialog,
    key_sequence_from_shortcut,
    shortcut_from_key_sequence,
)


_PORTABLE_TEXT = QKeySequence.SequenceFormat.PortableText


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

    @staticmethod
    def set_sequence(dialog: ShortcutDialog, combination: str) -> None:
        dialog._combination.setKeySequence(QKeySequence(combination, _PORTABLE_TEXT))

    @staticmethod
    def sequence_text(dialog: ShortcutDialog) -> str:
        return dialog._combination.keySequence().toString(_PORTABLE_TEXT)

    def test_qt_sequence_conversion_is_explicit_and_limited_to_one_chord(self) -> None:
        dialog = self.dialog()
        dialog.show()
        dialog._combination.setFocus()
        self.qt_application.processEvents()
        self.assertFalse(self.hotkey.active)
        QTest.keyClick(
            dialog._combination,
            Qt.Key.Key_1,
            Qt.KeyboardModifier.ControlModifier
            | Qt.KeyboardModifier.AltModifier
            | Qt.KeyboardModifier.ShiftModifier,
        )
        self.qt_application.processEvents()
        sequence = dialog._combination.keySequence()
        self.assertEqual("Ctrl+Alt+Shift+1", sequence.toString(_PORTABLE_TEXT))
        shortcut = shortcut_from_key_sequence(sequence)
        self.assertEqual(Shortcut("1", alt=True), shortcut)
        self.assertEqual("Ctrl+Alt+Shift+1", key_sequence_from_shortcut(shortcut).toString(_PORTABLE_TEXT))
        with self.assertRaisesRegex(ShortcutValidationError, "Solo se admite"):
            shortcut_from_key_sequence(QKeySequence("Ctrl+Shift+K, Ctrl+C", _PORTABLE_TEXT))
        with self.assertRaisesRegex(ShortcutValidationError, "combinación completa"):
            shortcut_from_key_sequence(QKeySequence())

    def test_assign_modify_remove_and_show_canonical_combination(self) -> None:
        dialog = self.dialog()
        self.assertIsInstance(dialog._combination, QKeySequenceEdit)
        self.assertEqual(1, dialog._combination.maximumSequenceLength())
        dialog._start_recording()
        self.assertFalse(self.hotkey.active)
        self.set_sequence(dialog, "Shift+Ctrl+F6")
        dialog._save.click()
        self.assertTrue(self.hotkey.active)
        self.assertEqual(Shortcut("F6"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertIn("Ctrl+Shift+F6", self.window._library_list.currentItem().text())
        reopened = self.dialog()
        self.assertEqual("Ctrl+Shift+F6", self.sequence_text(reopened))
        self.set_sequence(reopened, "Ctrl+Alt+Shift+F7")
        reopened._save.click()
        self.assertEqual(
            Shortcut("F7", alt=True),
            self.library.get(self.first.summary.identifier).summary.shortcut,
        )
        removing = self.dialog()
        removing._remove.click()
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertIn("Sin atajo propio", self.window._library_list.currentItem().text())

    def test_invalid_reserved_combination_remains_open_without_writing(self) -> None:
        dialog = self.dialog()
        self.set_sequence(dialog, "Ctrl+Shift+Tab")
        dialog._save.click()
        self.assertEqual(0, dialog.result())
        self.assertIn("Ctrl+Shift", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)

    def test_duplicate_explains_rejection_and_preserves_other_binding(self) -> None:
        self.application.assign_shortcut(self.first.summary.identifier, "Ctrl+Shift+K")
        dialog = self.dialog(self.second)
        self.set_sequence(dialog, "Ctrl+Shift+K")
        dialog._save.click()
        self.assertIn("otro fragmento", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.second.summary.identifier).summary.shortcut)

    def test_cancel_does_not_change_association(self) -> None:
        dialog = self.dialog()
        dialog._start_recording()
        self.assertFalse(self.hotkey.active)
        self.set_sequence(dialog, "Ctrl+Shift+K")
        dialog.reject()
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertTrue(self.hotkey.active)

    def test_external_conflict_is_reported_without_persisting(self) -> None:
        original_start = self.hotkey.start
        def start(on_activate, on_error):
            if any(binding.shortcut == Shortcut("K") for binding in self.hotkey.bindings):
                raise HotkeyRegistrationError("Ctrl+Shift+K")
            original_start(on_activate, on_error)
        self.hotkey.start = start
        dialog = self.dialog()
        dialog._start_recording()
        self.assertFalse(self.hotkey.active)
        self.set_sequence(dialog, "Ctrl+Shift+K")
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
        self.set_sequence(dialog, "Ctrl+Shift+K")
        dialog._save.click()
        self.assertIn("disponible", dialog._feedback.text())
        self.assertIsNone(self.library.get(self.first.summary.identifier).summary.shortcut)

    def test_preview_contains_transition_race_without_escaping_qt_slot(self) -> None:
        with patch.object(self.application, "read_fragment", side_effect=InvalidTransitionError("estado sintético")):
            self.window._show_selected_preview()
        self.assertEqual("", self.window._library_preview.toPlainText())


if __name__ == "__main__":
    unittest.main()
