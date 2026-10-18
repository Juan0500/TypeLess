"""Asignación explícita de un atajo a un fragmento existente."""

from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout

from typeless.application import TypeLessApplication
from typeless.domain import InvalidTransitionError
from typeless.domain.fragments import FragmentNotFoundError, FragmentSummary, FragmentValidationError
from typeless.domain.shortcuts import ShortcutValidationError


class ShortcutDialog(QDialog):
    def __init__(self, application: TypeLessApplication, fragment: FragmentSummary, parent=None) -> None:
        super().__init__(parent)
        self._application = application
        self._identifier = fragment.identifier
        self.setWindowTitle("Atajo del fragmento")
        self.resize(560, 240)
        layout = QVBoxLayout(self)
        explanation = QLabel(
            "Usa Ctrl+Shift y una letra A–Z, un número o F1 a F11. Ejemplo: Ctrl+Shift+F6. "
            "F8 sin modificadores sigue insertando el fragmento seleccionado. "
            "El atajo individual funciona aunque selecciones otro fragmento."
        )
        explanation.setWordWrap(True)
        layout.addWidget(explanation)
        self._combination = QLineEdit(str(fragment.shortcut) if fragment.shortcut else "")
        self._combination.setObjectName("fragmentShortcutEditor")
        self._combination.setMaxLength(64)
        self._combination.setPlaceholderText("Ctrl+Shift+F6")
        layout.addWidget(self._combination)
        self._feedback = QLabel("Evita comandos que uses en tu editor. Windows solo detecta conflictos globales.")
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

    def _remove_shortcut(self) -> None:
        self._combination.clear()
        self._save_changes()

    def _save_changes(self) -> None:
        combination = self._combination.text().strip() or None
        try:
            saved = self._application.assign_shortcut(self._identifier, combination)
        except (ShortcutValidationError, InvalidTransitionError, FragmentNotFoundError, FragmentValidationError) as error:
            self._feedback.setText(str(error))
            return
        if saved:
            self.accept()
        else:
            snapshot = self._application.snapshot
            self._feedback.setText(snapshot.error_message or snapshot.notice_message or "No se guardó el atajo.")
            if snapshot.error_message:
                self._save.setEnabled(False)
                self._remove.setEnabled(False)
