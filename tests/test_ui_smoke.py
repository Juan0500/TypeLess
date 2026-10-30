import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QLabel, QMessageBox, QPushButton, QRadioButton

from typeless.application import TypeLessApplication
from typeless.domain import CaptureMode, CaptureSession, SessionState
from typeless.ui import MainWindow


class FakeCapture:
    def start(self, on_event, on_error) -> None:
        self.on_event = on_event

    def stop(self) -> None:
        pass


class FakeInjector:
    def inject(self, text: str) -> None:
        pass


class FakeHotkey:
    shortcut = "F8"

    def start(self, on_activate, on_error) -> None:
        self.on_activate = on_activate

    def stop(self) -> None:
        pass


class MainWindowSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.qt_application = QApplication.instance() or QApplication(
            ["typeless-tests", "-platform", "offscreen"]
        )

    def setUp(self) -> None:
        self.application = TypeLessApplication(
            CaptureSession(), FakeCapture(), FakeInjector(), FakeHotkey()
        )
        self.window = MainWindow(self.application)
        self.qt_application.processEvents()

    def tearDown(self) -> None:
        self.window.close()
        self.qt_application.processEvents()

    def test_initial_state_is_visible(self) -> None:
        state_label = self.window.findChild(QLabel, "stateLabel")
        start_button = self.window.findChild(QPushButton, "startButton")

        self.assertEqual("Estado: Inactivo", state_label.text())
        self.assertTrue(start_button.isEnabled())

    def test_capture_controls_follow_state(self) -> None:
        start_button = self.window.findChild(QPushButton, "startButton")
        stop_button = self.window.findChild(QPushButton, "stopButton")
        cancel_button = self.window.findChild(QPushButton, "cancelButton")

        start_button.click()
        self.qt_application.processEvents()

        self.assertFalse(start_button.isEnabled())
        self.assertTrue(stop_button.isEnabled())
        self.assertTrue(cancel_button.isEnabled())

    def test_total_control_selection_returns_to_safe_mode(self) -> None:
        total_mode = self.window.findChild(QRadioButton, "totalModeRadio")
        safe_mode = self.window.findChild(QRadioButton, "safeModeRadio")
        start_button = self.window.findChild(QPushButton, "startButton")

        total_mode.setChecked(True)
        original_warning = QMessageBox.warning
        QMessageBox.warning = lambda *args, **kwargs: QMessageBox.StandardButton.Ok
        try:
            start_button.click()
            self.qt_application.processEvents()
        finally:
            QMessageBox.warning = original_warning

        self.assertTrue(safe_mode.isChecked())

    def test_total_control_real_confirmation_starts_capture(self) -> None:
        total_mode = self.window.findChild(QRadioButton, "totalModeRadio")
        safe_mode = self.window.findChild(QRadioButton, "safeModeRadio")
        start_button = self.window.findChild(QPushButton, "startButton")

        def accept_confirmation() -> None:
            for widget in QApplication.topLevelWidgets():
                if isinstance(widget, QMessageBox):
                    widget.button(QMessageBox.StandardButton.Ok).click()
                    return

        total_mode.setChecked(True)
        QTimer.singleShot(0, accept_confirmation)
        start_button.click()
        self.qt_application.processEvents()

        self.assertEqual(SessionState.CAPTURING_TOTAL, self.application.snapshot.state)
        self.assertEqual(CaptureMode.TOTAL_CONTROL, self.application.snapshot.review_mode)
        self.assertTrue(safe_mode.isChecked())


if __name__ == "__main__":
    unittest.main()
