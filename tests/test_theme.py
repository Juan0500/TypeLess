from dataclasses import fields
import unittest

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPalette
from PySide6.QtWidgets import QApplication, QLabel

from tests.test_ui_smoke import FakeCapture, FakeHotkey, FakeInjector
from typeless.application import TypeLessApplication
from typeless.domain import CaptureMode, CaptureSession
from typeless.domain.fragments import FragmentSummary, StoredFragment
from typeless.domain.shortcuts import Shortcut
from typeless.ui.fragment_dialog import FragmentDialog
from typeless.ui.main_window import MainWindow
from typeless.ui.shortcut_dialog import ShortcutDialog
from typeless.ui.theme import palette_for_scheme, semantic_colors


def _relative_luminance(color: QColor) -> float:
    channels = (color.redF(), color.greenF(), color.blueF())
    linear = tuple(
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    )
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(foreground: QColor, background: QColor) -> float:
    first, second = sorted((_relative_luminance(foreground), _relative_luminance(background)))
    return (second + 0.05) / (first + 0.05)


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.qt_application = QApplication.instance() or QApplication(
            ["typeless-theme-tests", "-platform", "offscreen"]
        )

    def setUp(self) -> None:
        self.application = TypeLessApplication(
            CaptureSession(), FakeCapture(), FakeInjector(), FakeHotkey()
        )
        self.window = MainWindow(self.application)
        self.addCleanup(self.window.close)

    def test_palette_and_semantic_tones_keep_readable_contrast(self) -> None:
        for scheme in (Qt.ColorScheme.Light, Qt.ColorScheme.Dark):
            with self.subTest(scheme=scheme):
                palette = palette_for_scheme(scheme)
                role_pairs = (
                    (QPalette.ColorRole.WindowText, QPalette.ColorRole.Window),
                    (QPalette.ColorRole.Text, QPalette.ColorRole.Base),
                    (QPalette.ColorRole.ButtonText, QPalette.ColorRole.Button),
                    (QPalette.ColorRole.HighlightedText, QPalette.ColorRole.Highlight),
                    (QPalette.ColorRole.PlaceholderText, QPalette.ColorRole.Base),
                )
                for foreground, background in role_pairs:
                    self.assertGreaterEqual(
                        _contrast(palette.color(foreground), palette.color(background)),
                        4.5,
                        (scheme, foreground, background),
                    )
                self.assertGreaterEqual(
                    _contrast(
                        palette.color(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText),
                        palette.color(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button),
                    ),
                    3.0,
                )
                colors = semantic_colors(scheme)
                for field in fields(colors):
                    tone = getattr(colors, field.name)
                    self.assertGreaterEqual(
                        _contrast(QColor(tone.foreground), QColor(tone.background)),
                        4.5,
                        (scheme, tone),
                    )

    def test_main_window_renders_capture_and_library_in_both_schemes(self) -> None:
        title = self.window.findChild(QLabel, "titleLabel")
        subtitle = self.window.findChild(QLabel, "subtitleLabel")
        self.assertEqual("", title.styleSheet())
        self.assertEqual("", subtitle.styleSheet())
        self.window._library_list.blockSignals(True)
        self.window._library_list.addItem("Ejemplo · Flujo Seguro · Ctrl+Shift+K")
        self.window._library_list.setEnabled(True)
        self.window._library_list.setCurrentRow(0)
        self.window._library_list.blockSignals(False)

        for scheme in (Qt.ColorScheme.Light, Qt.ColorScheme.Dark):
            with self.subTest(scheme=scheme):
                self.window._theme.apply_scheme(scheme)
                self.qt_application.processEvents()
                palette = title.palette()
                self.assertGreaterEqual(
                    _contrast(
                        palette.color(QPalette.ColorRole.WindowText),
                        palette.color(QPalette.ColorRole.Window),
                    ),
                    4.5,
                )
                for tab in (0, 1):
                    self.window._tabs.setCurrentIndex(tab)
                    image = QImage(self.window.size(), QImage.Format.Format_ARGB32)
                    image.fill(Qt.GlobalColor.transparent)
                    self.window.render(image)
                    self.assertFalse(image.isNull())

    def test_edit_and_shortcut_dialogs_inherit_each_scheme_and_render(self) -> None:
        summary = FragmentSummary(
            "theme-demo",
            "Ejemplo visual",
            CaptureMode.SAFE,
            "2026-11-15T00:00:00",
            "2026-11-15T00:00:00",
            Shortcut("K"),
        )
        fragment_dialog = FragmentDialog(
            self.application, StoredFragment(summary, "<button>Guardar</button>"), self.window
        )
        shortcut_dialog = ShortcutDialog(self.application, summary, self.window)
        self.addCleanup(fragment_dialog.close)
        self.addCleanup(shortcut_dialog.close)

        for scheme in (Qt.ColorScheme.Light, Qt.ColorScheme.Dark):
            with self.subTest(scheme=scheme):
                self.window._theme.apply_scheme(scheme)
                self.qt_application.processEvents()
                expected = palette_for_scheme(scheme).color(QPalette.ColorRole.Window)
                for dialog in (fragment_dialog, shortcut_dialog):
                    self.assertEqual(expected, dialog.palette().color(QPalette.ColorRole.Window))
                    image = QImage(dialog.size(), QImage.Format.Format_ARGB32)
                    image.fill(Qt.GlobalColor.transparent)
                    dialog.render(image)
                    self.assertFalse(image.isNull())


if __name__ == "__main__":
    unittest.main()
