"""Captura voluntaria y biblioteca local de fragmentos."""

from __future__ import annotations

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QCloseEvent, QFont, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QStyle,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from typeless.application import ApplicationSnapshot, TypeLessApplication
from typeless.domain.fragments import FragmentNotFoundError, FragmentValidationError
from typeless.ui.fragment_dialog import FragmentDialog
from typeless.ui.shortcut_dialog import ShortcutDialog
from typeless.ui.theme import SystemTheme, semantic_label_style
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
        self._last_revision = -1
        self._tray: QSystemTrayIcon | None = None
        self._library_signature = None

        self.setFont(QFont("Arial", 10))
        self.setWindowTitle("TypeLess")
        self.setMinimumSize(760, 700)
        self.resize(860, 800)
        self._theme = SystemTheme(self)
        self._build_interface()
        self._theme.changed.connect(self._apply_theme_styles)
        self._apply_theme_styles()
        self._configure_tray()

        self._bridge.received.connect(self._apply_snapshot)
        self._snapshot_listener = self._bridge.received.emit
        self._application.add_listener(self._snapshot_listener)

    def _build_interface(self) -> None:
        central = QWidget(self)
        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        title = QLabel("TypeLess")
        title.setObjectName("titleLabel")
        title_font = title.font()
        title_font.setPixelSize(26)
        title_font.setWeight(QFont.Weight.Bold)
        title.setFont(title_font)
        subtitle = QLabel("Captura voluntaria y reutilización local de fragmentos")
        subtitle.setObjectName("subtitleLabel")
        subtitle_font = subtitle.font()
        subtitle_font.setPixelSize(13)
        subtitle.setFont(subtitle_font)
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

        main_layout = root
        self._tabs = QTabWidget()
        capture_tab = QWidget()
        library_tab = QWidget()
        self._tabs.addTab(capture_tab, "Captura y revisión")
        self._tabs.addTab(library_tab, "Biblioteca")
        main_layout.addWidget(self._tabs, 1)
        root = QVBoxLayout(capture_tab)
        root.setSpacing(12)

        mode_title = QLabel("Modo para la próxima captura")
        mode_title_font = mode_title.font()
        mode_title_font.setWeight(QFont.Weight.DemiBold)
        mode_title.setFont(mode_title_font)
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

        self._stage_notice = QLabel("Flujo Seguro comprueba patrones sensibles antes de guardar. "
                                    "Control Total omite esa comprobación solo para una captura.")
        self._stage_notice.setObjectName("stageNoticeLabel")
        self._stage_notice.setWordWrap(True)
        root.addWidget(self._stage_notice)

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
        review_title_font = review_title.font()
        review_title_font.setWeight(QFont.Weight.DemiBold)
        review_title.setFont(review_title_font)
        root.addWidget(review_title)

        self._title_editor = QLineEdit()
        self._title_editor.setObjectName("fragmentTitleEditor")
        self._title_editor.setMaxLength(120)
        self._title_editor.setPlaceholderText("Título del fragmento (obligatorio para guardarlo)")
        root.addWidget(self._title_editor)

        self._review_editor = QPlainTextEdit()
        self._review_editor.setObjectName("reviewEditor")
        self._review_editor.setFont(QFont("Consolas", 11))
        self._review_editor.setPlaceholderText(
            "El contenido de la sesión aparecerá aquí para su revisión."
        )
        self._review_editor.setReadOnly(True)
        root.addWidget(self._review_editor, 1)

        review_controls = QHBoxLayout()
        self._approve_button = QPushButton("Aprobar fragmento")
        self._approve_button.setObjectName("approveButton")
        self._approve_button.setText("Guardar fragmento")
        self._recover_button = QPushButton("Restablecer")
        self._recover_button.setObjectName("recoverButton")
        review_controls.addWidget(self._approve_button)
        review_controls.addWidget(self._recover_button)
        review_controls.addStretch()
        root.addLayout(review_controls)

        self._fragment_label = QLabel("Selecciona un fragmento de la biblioteca para insertarlo.")
        self._fragment_label.setObjectName("fragmentLabel")
        root.addWidget(self._fragment_label)

        shortcut = QLabel(
            f"Para insertar el fragmento, selecciona otra aplicación y presiona "
            f"{self._application.shortcut}."
        )
        shortcut.setWordWrap(True)
        root.addWidget(shortcut)

        self._build_library(library_tab)
        self._tabs.currentChanged.connect(self._tab_changed)

        self._notice_label = QLabel()
        self._notice_label.setObjectName("noticeLabel")
        self._notice_label.setWordWrap(True)
        main_layout.addWidget(self._notice_label)

        self._error_label = QLabel()
        self._error_label.setObjectName("errorLabel")
        self._error_label.setWordWrap(True)
        self._error_label.hide()
        main_layout.addWidget(self._error_label)

        self._start_button.clicked.connect(self._start_capture)
        self._stop_button.clicked.connect(self._stop_capture)
        self._cancel_button.clicked.connect(self._cancel)
        self._approve_button.clicked.connect(self._approve_review)
        self._recover_button.clicked.connect(self._application.reset_error)

        self.setCentralWidget(central)

    def _build_library(self, tab: QWidget) -> None:
        layout = QVBoxLayout(tab)
        self._library_count = QLabel("Fragmentos guardados: 0")
        self._library_count.setObjectName("libraryCountLabel")
        layout.addWidget(self._library_count)
        self._library_list = QListWidget()
        self._library_list.setObjectName("fragmentList")
        self._library_list.currentRowChanged.connect(self._select_library_row)
        layout.addWidget(self._library_list, 1)
        self._library_preview = QPlainTextEdit()
        self._library_preview.setObjectName("libraryPreview")
        self._library_preview.setFont(QFont("Consolas", 11))
        self._library_preview.setReadOnly(True)
        self._library_preview.setPlaceholderText("Selecciona un fragmento para consultarlo y usarlo con F8.")
        layout.addWidget(self._library_preview, 1)
        buttons = QHBoxLayout()
        self._edit_button = QPushButton("Editar")
        self._edit_button.setObjectName("editFragmentButton")
        self._delete_button = QPushButton("Eliminar")
        self._delete_button.setObjectName("deleteFragmentButton")
        self._refresh_button = QPushButton("Actualizar biblioteca")
        self._shortcut_button = QPushButton("Atajo…")
        self._shortcut_button.setObjectName("assignShortcutButton")
        self._edit_button.clicked.connect(self._edit_fragment)
        self._delete_button.clicked.connect(self._delete_fragment)
        self._refresh_button.clicked.connect(self._refresh_library)
        self._shortcut_button.clicked.connect(self._edit_shortcut)
        buttons.addWidget(self._edit_button)
        buttons.addWidget(self._delete_button)
        buttons.addWidget(self._shortcut_button)
        buttons.addWidget(self._refresh_button)
        layout.addLayout(buttons)

    def _select_library_row(self, row: int) -> None:
        if row < 0:
            self._library_preview.clear()
            return
        item = self._library_list.item(row)
        try:
            self._application.select_fragment(item.data(Qt.ItemDataRole.UserRole))
        except (FragmentNotFoundError, FragmentValidationError, InvalidTransitionError) as error:
            self._show_warning(str(error))
            return
        self._show_selected_preview()

    def _show_selected_preview(self) -> None:
        snapshot = self._application.snapshot
        if snapshot.state is not SessionState.IDLE or snapshot.selected_fragment_id is None:
            self._library_preview.clear()
            return
        try:
            fragment = self._application.read_fragment(snapshot.selected_fragment_id)
        except (InvalidTransitionError, FragmentValidationError):
            self._library_preview.clear()
            return
        self._library_preview.setPlainText(fragment.text if fragment else "")

    def _edit_shortcut(self) -> None:
        snapshot = self._application.snapshot
        summary = next((item for item in snapshot.fragments if item.identifier == snapshot.selected_fragment_id), None)
        if summary is None or snapshot.state is not SessionState.IDLE or snapshot.shutting_down:
            return
        dialog = ShortcutDialog(self._application, summary, self)
        with self._application.suspend_injection():
            dialog.exec()
        dialog.deleteLater()
        self._show_selected_preview()

    def _tab_changed(self, index: int) -> None:
        if index == 1:
            self._show_selected_preview()

    def _refresh_library(self) -> None:
        self._application.refresh_library()
        self._show_selected_preview()

    def _edit_fragment(self) -> None:
        identifier = self._application.snapshot.selected_fragment_id
        if identifier is None:
            return
        try:
            fragment = self._application.read_fragment(identifier)
        except (InvalidTransitionError, FragmentValidationError) as error:
            self._show_warning(str(error))
            return
        if fragment is not None:
            dialog = FragmentDialog(self._application, fragment, self)
            with self._application.suspend_injection():
                dialog.exec()
            dialog.deleteLater()
            self._show_selected_preview()

    def _delete_fragment(self) -> None:
        identifier = self._application.snapshot.selected_fragment_id
        if identifier is None:
            return
        with self._application.suspend_injection():
            answer = QMessageBox.question(
                self, "Eliminar fragmento", "¿Eliminar el fragmento seleccionado de la biblioteca?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                self._application.delete_fragment(identifier)
            except (InvalidTransitionError, FragmentValidationError) as error:
                self._show_warning(str(error))
                return
            self._library_preview.clear()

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
                "Esta captura omitirá el filtro preventivo al guardar. "
                "El contenido seguirá cifrándose antes de almacenarse. "
                "La siguiente captura volverá a Flujo Seguro.",
                QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer != QMessageBox.StandardButton.Ok:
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
            self._application.approve_review(self._review_editor.toPlainText(), self._title_editor.text())
        except (EmptyCaptureError, FragmentValidationError, InvalidTransitionError) as error:
            self._show_warning(str(error))

    def _apply_snapshot(self, snapshot: ApplicationSnapshot) -> None:
        if snapshot.revision <= self._last_revision:
            return
        self._last_revision = snapshot.revision
        state = snapshot.state
        capturing = state in {
            SessionState.CAPTURING_SAFE,
            SessionState.CAPTURING_TOTAL,
        }
        reviewing = state is SessionState.REVIEWING and not snapshot.shutting_down
        idle = state is SessionState.IDLE and not snapshot.shutting_down
        error = state is SessionState.ERROR

        state_text, state_style = self._state_presentation(state)
        if snapshot.shutting_down and not snapshot.error_message:
            state_text = "Cerrando"
        self._state_label.setText(f"Estado: {state_text}")
        self._state_label.setStyleSheet(state_style)

        total_active = snapshot.review_mode is CaptureMode.TOTAL_CONTROL
        self._mode_label.setText("Control Total" if total_active else "Flujo Seguro")
        mode_tone = self._theme.colors.total_mode if total_active else self._theme.colors.safe_mode
        self._mode_label.setStyleSheet(semantic_label_style(mode_tone))

        if capturing:
            self._review_editor.setPlainText(snapshot.current_text)
            cursor = self._review_editor.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.End)
            self._review_editor.setTextCursor(cursor)
        elif reviewing and self._last_state is not SessionState.REVIEWING:
            self._review_editor.setPlainText(snapshot.current_text)
        elif idle or error:
            self._review_editor.clear()
            self._title_editor.clear()

        self._review_editor.setReadOnly(not reviewing)
        self._title_editor.setEnabled(reviewing)
        self._start_button.setEnabled(idle)
        self._stop_button.setEnabled(capturing)
        self._cancel_button.setEnabled(capturing or reviewing)
        self._approve_button.setEnabled(reviewing)
        self._recover_button.setEnabled(error and not snapshot.shutting_down)
        self._safe_mode.setEnabled(idle)
        self._total_mode.setEnabled(idle)

        self._fragment_label.setText("Fragmento seleccionado disponible para insertar con F8."
                                     if snapshot.fragment_available else "Selecciona un fragmento de la biblioteca para insertarlo.")
        self._tabs.setTabEnabled(1, snapshot.persistent_storage)
        library_enabled = idle and snapshot.persistent_storage
        self._library_list.setEnabled(library_enabled)
        self._edit_button.setEnabled(library_enabled and snapshot.fragment_available)
        self._delete_button.setEnabled(library_enabled and snapshot.fragment_available)
        self._shortcut_button.setEnabled(library_enabled and snapshot.fragment_available)
        self._refresh_button.setEnabled(library_enabled)
        if snapshot.fragments != self._library_signature:
            self._library_signature = snapshot.fragments
            self._library_list.blockSignals(True)
            self._library_list.clear()
            for summary in snapshot.fragments:
                mode_name = "Control Total" if summary.mode is CaptureMode.TOTAL_CONTROL else "Flujo Seguro"
                shortcut_name = str(summary.shortcut) if summary.shortcut else "Sin atajo propio"
                item = QListWidgetItem(f"{summary.title} · {mode_name} · {shortcut_name}")
                item.setData(Qt.ItemDataRole.UserRole, summary.identifier)
                self._library_list.addItem(item)
            self._library_list.blockSignals(False)
            self._library_preview.clear()
        self._library_list.blockSignals(True)
        for row in range(self._library_list.count()):
            if self._library_list.item(row).data(Qt.ItemDataRole.UserRole) == snapshot.selected_fragment_id:
                self._library_list.setCurrentRow(row)
                break
        self._library_list.blockSignals(False)
        self._library_count.setText(f"Fragmentos guardados: {len(snapshot.fragments)}")
        if not idle:
            self._library_preview.clear()
        self._notice_label.setText(snapshot.notice_message or "")
        self._notice_label.setVisible(bool(snapshot.notice_message))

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
        colors = self._theme.colors
        presentations = {
            SessionState.IDLE: (
                "Inactivo",
                semantic_label_style(colors.idle),
            ),
            SessionState.CAPTURING_SAFE: (
                "Capturando",
                semantic_label_style(colors.capture_safe),
            ),
            SessionState.CAPTURING_TOTAL: (
                "Capturando",
                semantic_label_style(colors.capture_total),
            ),
            SessionState.REVIEWING: (
                "Revisando",
                semantic_label_style(colors.reviewing),
            ),
            SessionState.INJECTING: (
                "Insertando",
                semantic_label_style(colors.injecting),
            ),
            SessionState.ERROR: (
                "Error",
                semantic_label_style(colors.error),
            ),
        }
        return presentations[state]

    def _apply_theme_styles(self) -> None:
        colors = self._theme.colors
        self._stage_notice.setStyleSheet(semantic_label_style(colors.info, padding=8))
        self._notice_label.setStyleSheet(semantic_label_style(colors.info, padding=8))
        self._error_label.setStyleSheet(semantic_label_style(colors.error, padding=8))
        state = self._last_state or SessionState.IDLE
        self._state_label.setStyleSheet(self._state_presentation(state)[1])
        mode_tone = (
            colors.total_mode if self._mode_label.text() == "Control Total" else colors.safe_mode
        )
        self._mode_label.setStyleSheet(semantic_label_style(mode_tone))
        self.update()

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
        if not self._application.shutdown():
            event.ignore()
            return
        self._application.remove_listener(self._snapshot_listener)
        if self._tray is not None:
            self._tray.hide()
        event.accept()

