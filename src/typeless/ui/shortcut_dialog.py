"""Asignación explícita de un atajo a un fragmento existente."""

from PySide6.QtCore import QEvent
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QKeySequenceEdit,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from typeless.application import TypeLessApplication
from typeless.domain import InvalidTransitionError
from typeless.domain.fragments import FragmentNotFoundError, FragmentSummary, FragmentValidationError
from typeless.domain.shortcuts import Shortcut, ShortcutValidationError


_PORTABLE_TEXT = QKeySequence.SequenceFormat.PortableText


def shortcut_from_key_sequence(sequence: QKeySequence) -> Shortcut:
    """Convierte explícitamente el acorde de Qt al formato interno validado."""
    if not isinstance(sequence, QKeySequence) or sequence.isEmpty():
        raise ShortcutValidationError("Presiona una combinación completa antes de guardarla.")
    if sequence.count() != 1:
        raise ShortcutValidationError("Solo se admite una combinación de teclas por atajo.")
    portable = sequence.toString(_PORTABLE_TEXT)
    if not portable:
        raise ShortcutValidationError("Presiona una combinación completa antes de guardarla.")
    return Shortcut.parse(portable)


def key_sequence_from_shortcut(shortcut: Shortcut | None) -> QKeySequence:
    """Reconstruye el valor visible sin depender de nombres localizados de Qt."""
    return QKeySequence() if shortcut is None else QKeySequence(str(shortcut), _PORTABLE_TEXT)


class ShortcutDialog(QDialog):
    def __init__(self, application: TypeLessApplication, fragment: FragmentSummary, parent=None) -> None:
        super().__init__(parent)
        self._application = application
        self._identifier = fragment.identifier
        self._recording = False
        self.setWindowTitle("Atajo del fragmento")
        self.resize(560, 240)
        layout = QVBoxLayout(self)
        explanation = QLabel(
            "Haz clic en el campo y presiona Ctrl+Shift, con Alt opcional, más una letra A–Z, "
            "un número o F1 a F11. Ejemplo: Ctrl+Alt+Shift+1. "
            "F8 sin modificadores sigue insertando el fragmento seleccionado."
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        self._combination = QKeySequenceEdit(key_sequence_from_shortcut(fragment.shortcut))
        self._combination.setObjectName("fragmentShortcutEditor")
        self._combination.setMaximumSequenceLength(1)
        self._combination.setClearButtonEnabled(True)
        self._combination.installEventFilter(self)
        self._combination.keySequenceChanged.connect(self._show_detected_sequence)
        layout.addWidget(self._combination)
        self._feedback = QLabel(
            "Los atajos globales se pausan únicamente mientras este campo tiene el foco."
        )
        self._feedback.setWordWrap(True)
        layout.addWidget(self._feedback)
        buttons = QHBoxLayout()
        self._save = QPushButton("Guardar atajo")
        self._remove = QPushButton("Quitar atajo")
        cancel = QPushButton("Cancelar")
        self._save.clicked.connect(self._save_changes)
        self._remove.clicked.connect(self._remove_shortcut)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(self._save)
        buttons.addWidget(self._remove)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)

    def eventFilter(self, watched, event) -> bool:
        if watched is self._combination:
            if event.type() is QEvent.Type.FocusIn:
                self._start_recording()
            elif event.type() is QEvent.Type.FocusOut:
                self._finish_recording()
        return super().eventFilter(watched, event)

    def _start_recording(self) -> None:
        if self._recording:
            return
        try:
            started = self._application.begin_shortcut_recording()
        except (InvalidTransitionError, FragmentValidationError) as error:
            self._feedback.setText(str(error))
            return
        if not started:
            self._show_application_error("No fue posible iniciar el registro del atajo.")
            return
        self._recording = True
        self._feedback.setText(
            "Registro activo: presiona la combinación. Los atajos globales están pausados."
        )

    def _finish_recording(self) -> bool:
        if not self._recording:
            if self._application.finish_shortcut_recording():
                return True
            self._show_application_error("Los atajos no están disponibles en el estado actual.")
            return False
        self._recording = False
        if self._application.finish_shortcut_recording():
            return True
        self._show_application_error("No fue posible restaurar los atajos globales.")
        return False

    def _show_detected_sequence(self, sequence: QKeySequence) -> None:
        if sequence.isEmpty():
            self._feedback.setText("Campo vacío. Presiona una combinación o usa «Quitar atajo».")
            return
        try:
            shortcut = shortcut_from_key_sequence(sequence)
        except ShortcutValidationError as error:
            self._feedback.setText(str(error))
            return
        self._feedback.setText(f"Combinación detectada: {shortcut}.")

    def _remove_shortcut(self) -> None:
        self._apply_shortcut(None)

    def _save_changes(self) -> None:
        if not self._finish_recording():
            return
        try:
            shortcut = shortcut_from_key_sequence(self._combination.keySequence())
        except ShortcutValidationError as error:
            self._feedback.setText(str(error))
            return
        self._apply_shortcut(str(shortcut), recording_finished=True)

    def _apply_shortcut(self, combination: str | None, recording_finished: bool = False) -> None:
        if not recording_finished and not self._finish_recording():
            return
        try:
            saved = self._application.assign_shortcut(self._identifier, combination)
        except (ShortcutValidationError, InvalidTransitionError, FragmentNotFoundError,
                FragmentValidationError) as error:
            self._feedback.setText(str(error))
            return
        if saved:
            self.accept()
            return
        self._show_application_error("No se guardó el atajo.")

    def _show_application_error(self, fallback: str) -> None:
        snapshot = self._application.snapshot
        self._feedback.setText(snapshot.error_message or snapshot.notice_message or fallback)
        if snapshot.error_message:
            self._save.setEnabled(False)
            self._remove.setEnabled(False)

    def done(self, result: int) -> None:
        self._finish_recording()
        super().done(result)
