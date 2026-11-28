"""Paleta visual de TypeLess adaptada al esquema de color del sistema."""

from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QWidget


@dataclass(frozen=True, slots=True)
class SemanticTone:
    background: str
    foreground: str
    border: str


@dataclass(frozen=True, slots=True)
class ThemeColors:
    info: SemanticTone
    error: SemanticTone
    idle: SemanticTone
    capture_safe: SemanticTone
    capture_total: SemanticTone
    reviewing: SemanticTone
    injecting: SemanticTone
    safe_mode: SemanticTone
    total_mode: SemanticTone


_LIGHT_COLORS = ThemeColors(
    info=SemanticTone("#eff6ff", "#1e3a8a", "#bfdbfe"),
    error=SemanticTone("#fee2e2", "#991b1b", "#fecaca"),
    idle=SemanticTone("#e5e7eb", "#111827", "#d1d5db"),
    capture_safe=SemanticTone("#dbeafe", "#1e40af", "#93c5fd"),
    capture_total=SemanticTone("#ffedd5", "#9a3412", "#fdba74"),
    reviewing=SemanticTone("#ede9fe", "#5b21b6", "#c4b5fd"),
    injecting=SemanticTone("#cffafe", "#155e75", "#67e8f9"),
    safe_mode=SemanticTone("#dcfce7", "#166534", "#86efac"),
    total_mode=SemanticTone("#fef3c7", "#92400e", "#fcd34d"),
)

_DARK_COLORS = ThemeColors(
    info=SemanticTone("#172554", "#dbeafe", "#1e40af"),
    error=SemanticTone("#450a0a", "#fecaca", "#991b1b"),
    idle=SemanticTone("#374151", "#f9fafb", "#4b5563"),
    capture_safe=SemanticTone("#1e3a5f", "#dbeafe", "#2563eb"),
    capture_total=SemanticTone("#4a260f", "#fed7aa", "#9a3412"),
    reviewing=SemanticTone("#3b1f5f", "#ede9fe", "#7e22ce"),
    injecting=SemanticTone("#164e63", "#cffafe", "#0e7490"),
    safe_mode=SemanticTone("#14532d", "#dcfce7", "#15803d"),
    total_mode=SemanticTone("#4a3508", "#fef3c7", "#a16207"),
)


def palette_for_scheme(scheme: Qt.ColorScheme) -> QPalette:
    """Construye roles coherentes para controles nativos claros u oscuros."""
    dark = scheme == Qt.ColorScheme.Dark
    colors = {
        QPalette.ColorRole.Window: "#1f2329" if dark else "#f6f7f9",
        QPalette.ColorRole.WindowText: "#f3f4f6" if dark else "#1f2937",
        QPalette.ColorRole.Base: "#15191e" if dark else "#ffffff",
        QPalette.ColorRole.AlternateBase: "#252a31" if dark else "#f3f4f6",
        QPalette.ColorRole.Text: "#f9fafb" if dark else "#111827",
        QPalette.ColorRole.Button: "#30363d" if dark else "#f3f4f6",
        QPalette.ColorRole.ButtonText: "#f3f4f6" if dark else "#111827",
        QPalette.ColorRole.BrightText: "#ffffff",
        QPalette.ColorRole.Highlight: "#2563eb",
        QPalette.ColorRole.HighlightedText: "#ffffff",
        QPalette.ColorRole.PlaceholderText: "#a1a1aa" if dark else "#6b7280",
        QPalette.ColorRole.ToolTipBase: "#111827" if dark else "#ffffff",
        QPalette.ColorRole.ToolTipText: "#f9fafb" if dark else "#111827",
        QPalette.ColorRole.Link: "#60a5fa" if dark else "#1d4ed8",
        QPalette.ColorRole.LinkVisited: "#c4b5fd" if dark else "#6d28d9",
        QPalette.ColorRole.Light: "#4b5563" if dark else "#ffffff",
        QPalette.ColorRole.Midlight: "#374151" if dark else "#e5e7eb",
        QPalette.ColorRole.Mid: "#6b7280" if dark else "#9ca3af",
        QPalette.ColorRole.Dark: "#111827" if dark else "#6b7280",
        QPalette.ColorRole.Shadow: "#000000" if dark else "#111827",
    }
    palette = QPalette()
    for role, color in colors.items():
        palette.setColor(role, QColor(color))

    disabled_text = QColor("#7d8590" if dark else "#6b7280")
    disabled_base = QColor("#1b1f24" if dark else "#f3f4f6")
    disabled_button = QColor("#262c33" if dark else "#e5e7eb")
    for role in (
        QPalette.ColorRole.WindowText,
        QPalette.ColorRole.Text,
        QPalette.ColorRole.ButtonText,
        QPalette.ColorRole.PlaceholderText,
    ):
        palette.setColor(QPalette.ColorGroup.Disabled, role, disabled_text)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Base, disabled_base)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, disabled_button)
    palette.setColor(
        QPalette.ColorGroup.Disabled,
        QPalette.ColorRole.Highlight,
        QColor("#374151" if dark else "#d1d5db"),
    )
    palette.setColor(
        QPalette.ColorGroup.Disabled,
        QPalette.ColorRole.HighlightedText,
        disabled_text,
    )
    return palette


def semantic_colors(scheme: Qt.ColorScheme) -> ThemeColors:
    return _DARK_COLORS if scheme == Qt.ColorScheme.Dark else _LIGHT_COLORS


def semantic_label_style(tone: SemanticTone, padding: int = 6) -> str:
    return (
        f"background-color: {tone.background}; color: {tone.foreground}; "
        f"border: 1px solid {tone.border}; border-radius: 4px; padding: {padding}px;"
    )


class SystemTheme(QObject):
    """Aplica el esquema de Windows a una ventana y sigue sus cambios."""

    changed = Signal()

    def __init__(self, target: QWidget) -> None:
        super().__init__(target)
        self._application = QApplication.instance()
        if self._application is None:
            raise RuntimeError("Se requiere QApplication antes de configurar el tema visual.")
        self._hints = QApplication.styleHints()
        self._scheme = self._resolve_scheme(self._hints.colorScheme())
        self._application.setPalette(palette_for_scheme(self._scheme))
        self._hints.colorSchemeChanged.connect(self.apply_scheme)

    @property
    def colors(self) -> ThemeColors:
        return semantic_colors(self._scheme)

    @property
    def scheme(self) -> Qt.ColorScheme:
        return self._scheme

    def apply_scheme(self, scheme: Qt.ColorScheme) -> None:
        resolved = self._resolve_scheme(scheme)
        self._scheme = resolved
        self._application.setPalette(palette_for_scheme(resolved))
        self.changed.emit()

    @staticmethod
    def _resolve_scheme(scheme: Qt.ColorScheme) -> Qt.ColorScheme:
        if scheme != Qt.ColorScheme.Unknown:
            return scheme
        palette = QApplication.palette()
        window = palette.color(QPalette.ColorRole.Window)
        text = palette.color(QPalette.ColorRole.WindowText)
        return Qt.ColorScheme.Dark if window.lightness() < text.lightness() else Qt.ColorScheme.Light
