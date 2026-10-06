"""Ventana principal de la demostración en memoria."""

from __future__ import annotations

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QCloseEvent, QFont, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QStyle,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from typeless.application import ApplicationSnapshot, TypeLessApplication
from typeless.domain import (
    CaptureMode,
    EmptyCaptureError,
    InvalidTransitionError,
    SessionState,
)


class SnapshotBridge(QObject):
    received = Signal(object)


class MainWindow(QMainWindow):
    def __init__(self, application: TypeLessApplication) -> None:
        super().__init__()
        self._application = application
        self._bridge = SnapshotBridge(self)
        self._last_state: SessionState | None = None
        self._tray: QSystemTrayIcon | None = None

        self.setFont(QFont("Arial", 10))
        self.setWindowTitle("TypeLess")
        self.setMinimumSize(720, 610)
        self.resize(780, 650)
        self._build_interface()
        self._configure_tray()

        self._bridge.received.connect(self._apply_snapshot)
        self._application.add_listener(self._bridge.received.emit)

    def _build_interface(self) -> None:
        central = QWidget(self)
        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("TypeLess")
        title.setObjectName("titleLabel")
        title.setStyleSheet("font-size: 26px; font-weight: 700;")
        subtitle = QLabel("Captura voluntaria y reutilización local de fragmentos")
        subtitle.setStyleSheet("font-size: 13px;")
        root.addWidget(title)
        root.addWidget(subtitle)

        status_frame = QFrame()
        status_frame.setFrameShape(QFrame.Shape.StyledPanel)
        status_layout = QHBoxLayout(status_frame)
        self._state_label = QLabel("Estado: Inactivo")
        self._state_label.setObjectName("stateLabel")
        self._state_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._mode_label = QLabel("Flujo Seguro")
        self._mode_label.setObjectName("modeLabel")
        self._mode_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_layout.addWidget(self._state_label)
        status_layout.addWidget(self._mode_label)
        root.addWidget(status_frame)

        mode_title = QLabel("Modo para la próxima captura")
        mode_title.setStyleSheet("font-weight: 600;")
        root.addWidget(mode_title)

        mode_layout = QHBoxLayout()
        self._safe_mode = QRadioButton("Flujo Seguro")
        self._safe_mode.setObjectName("safeModeRadio")
        self._safe_mode.setChecked(True)
        self._total_mode = QRadioButton("Control Total")
        self._total_mode.setObjectName("totalModeRadio")
        mode_layout.addWidget(self._safe_mode)
        mode_layout.addWidget(self._total_mode)
        mode_layout.addStretch()
        root.addLayout(mode_layout)

        stage_notice = QLabel(
            "Prototipo en memoria: el filtrado preventivo y el almacenamiento "
            "cifrado se incorporarán en la siguiente etapa."
        )
        stage_notice.setObjectName("stageNoticeLabel")
        stage_notice.setWordWrap(True)
        stage_notice.setStyleSheet(
            "background: #eff6ff; color: #1e3a8a; padding: 8px; "
            "border: 1px solid #bfdbfe; border-radius: 4px;"
        )
        root.addWidget(stage_notice)

        controls = QHBoxLayout()
        self._start_button = QPushButton("Iniciar captura")
        self._start_button.setObjectName("startButton")
        self._stop_button = QPushButton("Detener")
        self._stop_button.setObjectName("stopButton")
        self._cancel_button = QPushButton("Cancelar")
        self._cancel_button.setObjectName("cancelButton")
        controls.addWidget(self._start_button)
        controls.addWidget(self._stop_button)
        controls.addWidget(self._cancel_button)
        root.addLayout(controls)

        review_title = QLabel("Fragmento capturado")
        review_title.setStyleSheet("font-weight: 600;")
        root.addWidget(review_title)

        self._review_editor = QPlainTextEdit()
        self._review_editor.setObjectName("reviewEditor")
        self._review_editor.setPlaceholderText(
            "El contenido de la sesión aparecerá aquí para su revisión."
        )
        self._review_editor.setReadOnly(True)
        root.addWidget(self._review_editor, 1)

        review_controls = QHBoxLayout()
        self._approve_button = QPushButton("Aprobar fragmento")
        self._approve_button.setObjectName("approveButton")
        self._recover_button = QPushButton("Restablecer")
        self._recover_button.setObjectName("recoverButton")
        review_controls.addWidget(self._approve_button)
        review_controls.addWidget(self._recover_button)
        review_controls.addStretch()
        root.addLayout(review_controls)

        self._fragment_label = QLabel("No hay un fragmento temporal aprobado.")
        self._fragment_label.setObjectName("fragmentLabel")
        root.addWidget(self._fragment_label)

        shortcut = QLabel(
            f"Para insertar el fragmento, selecciona otra aplicación y presiona "
            f"{self._application.shortcut}."
        )
        shortcut.setWordWrap(True)
        root.addWidget(shortcut)

        self._error_label = QLabel()
        self._error_label.setObjectName("errorLabel")
        self._error_label.setWordWrap(True)
        self._error_label.setStyleSheet(
            "background: #fee2e2; color: #991b1b; padding: 8px; "
            "border: 1px solid #fecaca; border-radius: 4px;"
        )
        self._error_label.hide()
        root.addWidget(self._error_label)

        self._start_button.clicked.connect(self._start_capture)
        self._stop_button.clicked.connect(self._stop_capture)
        self._cancel_button.clicked.connect(self._cancel)
        self._approve_button.clicked.connect(self._approve_review)
        self._recover_button.clicked.connect(self._application.reset_error)

        self.setCentralWidget(central)

    def _configure_tray(self) -> None:
        icon = QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.setWindowIcon(icon)
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        tray = QSystemTrayIcon(icon, self)
        menu = QMenu(self)
        show_action = menu.addAction("Mostrar TypeLess")
        exit_action = menu.addAction("Salir")
        show_action.triggered.connect(self._show_from_tray)
        exit_action.triggered.connect(self.close)
        tray.setContextMenu(menu)
        tray.setToolTip("TypeLess - Inactivo")
        tray.activated.connect(self._tray_activated)
        tray.show()
        self._tray = tray

    def _start_capture(self) -> None:
        mode = CaptureMode.SAFE
        if self._total_mode.isChecked():
            answer = QMessageBox.warning(
                self,
                "Activar Control Total",
                "Control Total quedará identificado únicamente para esta captura. "
                "En el prototipo actual no se aplica filtrado ni almacenamiento; "
                "el contenido permanecerá en memoria hasta su descarte.",
                QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer is not QMessageBox.StandardButton.Ok:
                return
            mode = CaptureMode.TOTAL_CONTROL

        try:
            self._application.start_capture(mode)
        except InvalidTransitionError as error:
            self._show_warning(str(error))
        finally:
            if mode is CaptureMode.TOTAL_CONTROL:
                self._safe_mode.setChecked(True)

    def _stop_capture(self) -> None:
        try:
            self._application.stop_capture()
        except InvalidTransitionError as error:
            self._show_warning(str(error))

    def _cancel(self) -> None:
        try:
            self._application.cancel()
        except InvalidTransitionError as error:
            self._show_warning(str(error))

    def _approve_review(self) -> None:
        try:
            self._application.approve_review(self._review_editor.toPlainText())
        except (EmptyCaptureError, InvalidTransitionError) as error:
            self._show_warning(str(error))

    def _apply_snapshot(self, snapshot: ApplicationSnapshot) -> None:
        state = snapshot.state
        capturing = state in {
            SessionState.CAPTURING_SAFE,
            SessionState.CAPTURING_TOTAL,
        }
        reviewing = state is SessionState.REVIEWING
        idle = state is SessionState.IDLE
        error = state is SessionState.ERROR

        state_text, state_style = self._state_presentation(state)
        self._state_label.setText(f"Estado: {state_text}")
        self._state_label.setStyleSheet(state_style)

        total_active = state is SessionState.CAPTURING_TOTAL
        self._mode_label.setText("Control Total" if total_active else "Flujo Seguro")
        self._mode_label.setStyleSheet(
            "background: #fef3c7; color: #92400e; padding: 6px; border-radius: 4px;"
            if total_active
            else "background: #dcfce7; color: #166534; padding: 6px; border-radius: 4px;"
        )

        if capturing:
            self._review_editor.setPlainText(snapshot.current_text)
            cursor = self._review_editor.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            self._review_editor.setTextCursor(cursor)
        elif reviewing and self._last_state is not SessionState.REVIEWING:
            self._review_editor.setPlainText(snapshot.current_text)
        elif idle and self._last_state is SessionState.REVIEWING:
            self._review_editor.clear()

        self._review_editor.setReadOnly(not reviewing)
        self._start_button.setEnabled(idle)
        self._stop_button.setEnabled(capturing)
        self._cancel_button.setEnabled(capturing or reviewing)
        self._approve_button.setEnabled(reviewing)
        self._recover_button.setEnabled(error)
        self._safe_mode.setEnabled(idle)
        self._total_mode.setEnabled(idle)

        self._fragment_label.setText(
            "Fragmento temporal disponible para insertar."
            if snapshot.fragment_available
            else "No hay un fragmento temporal aprobado."
        )

        if snapshot.error_message:
            self._error_label.setText(snapshot.error_message)
            self._error_label.show()
            if self._tray is not None and self._last_state is not SessionState.ERROR:
                self._tray.showMessage(
                    "TypeLess",
                    snapshot.error_message,
                    QSystemTrayIcon.MessageIcon.Warning,
                )
        else:
            self._error_label.hide()

        if self._tray is not None:
            self._tray.setToolTip(f"TypeLess - {state_text}")
        self._last_state = state

    def _state_presentation(self, state: SessionState) -> tuple[str, str]:
        presentations = {
            SessionState.IDLE: (
                "Inactivo",
                "background: #e5e7eb; color: #111827; padding: 6px; border-radius: 4px;",
            ),
            SessionState.CAPTURING_SAFE: (
                "Capturando",
                "background: #dbeafe; color: #1e40af; padding: 6px; border-radius: 4px;",
            ),
            SessionState.CAPTURING_TOTAL: (
                "Capturando",
                "background: #ffedd5; color: #9a3412; padding: 6px; border-radius: 4px;",
            ),
            SessionState.REVIEWING: (
                "Revisando",
                "background: #ede9fe; color: #5b21b6; padding: 6px; border-radius: 4px;",
            ),
            SessionState.INJECTING: (
                "Insertando",
                "background: #cffafe; color: #155e75; padding: 6px; border-radius: 4px;",
            ),
            SessionState.ERROR: (
                "Error",
                "background: #fee2e2; color: #991b1b; padding: 6px; border-radius: 4px;",
            ),
        }
        return presentations[state]

    def _tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason is QSystemTrayIcon.ActivationReason.Trigger:
            self._show_from_tray()

    def _show_from_tray(self) -> None:
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "TypeLess", message)

    def closeEvent(self, event: QCloseEvent) -> None:
        self._application.shutdown()
        if self._tray is not None:
            self._tray.hide()
        event.accept()

