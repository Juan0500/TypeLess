"""Edición explícita de un fragmento guardado."""

from PySide6.QtWidgets import (
    QCheckBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPlainTextEdit, QPushButton, QVBoxLayout,
)
from PySide6.QtGui import QFont

from typeless.application import TypeLessApplication
from typeless.domain import CaptureMode, InvalidTransitionError
from typeless.domain.fragments import FragmentValidationError, StoredFragment


class FragmentDialog(QDialog):
    def __init__(self, application: TypeLessApplication, fragment: StoredFragment, parent=None) -> None:
        super().__init__(parent)
        self._application = application
        self._identifier = fragment.summary.identifier
        self.setWindowTitle("Editar fragmento")
        self.resize(650, 480)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Título"))
        self._title = QLineEdit(fragment.summary.title)
        self._title.setMaxLength(120)
        self._title.setObjectName("editFragmentTitle")
        layout.addWidget(self._title)
        self._editor = QPlainTextEdit(fragment.text)
        self._editor.setObjectName("editFragmentText")
        self._editor.setFont(QFont("Consolas", 11))
        layout.addWidget(self._editor, 1)
        self._total = QCheckBox("Control Total solo para esta edición")
        self._total.setObjectName("editTotalControl")
        self._total.toggled.connect(self._confirm_total)
        layout.addWidget(self._total)
        self._feedback = QLabel("Flujo Seguro: se comprobará el contenido antes de guardar.")
        self._feedback.setWordWrap(True)
        layout.addWidget(self._feedback)
        buttons = QHBoxLayout()
        self._save = QPushButton("Guardar cambios")
        self._save.setObjectName("saveFragmentChanges")
        cancel = QPushButton("Cancelar")
        self._save.clicked.connect(self._save_changes)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(self._save)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)
        self.finished.connect(self._clear_content)

    def _confirm_total(self, checked: bool) -> None:
        if checked:
            answer = QMessageBox.warning(
                self, "Activar Control Total",
                "Esta edición omitirá el filtro preventivo. El contenido se guardará cifrado. "
                "La próxima edición volverá a Flujo Seguro.",
                QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer != QMessageBox.StandardButton.Ok:
                self._total.setChecked(False)

    def _save_changes(self) -> None:
        mode = CaptureMode.TOTAL_CONTROL if self._total.isChecked() else CaptureMode.SAFE
        try:
            saved = self._application.update_fragment(
                self._identifier, self._title.text(), self._editor.toPlainText(), mode,
            )
        except (FragmentValidationError, InvalidTransitionError) as error:
            self._feedback.setText(str(error))
            return
        if saved:
            self.accept()
        else:
            snapshot = self._application.snapshot
            self._feedback.setText(snapshot.error_message or snapshot.notice_message or "No se guardaron los cambios.")
            if snapshot.error_message:
                self._save.setEnabled(False)

    def _clear_content(self) -> None:
        self._editor.clear()
        self._title.clear()
