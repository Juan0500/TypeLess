"""Coordinación de captura, revisión e inyección en memoria."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from threading import RLock

from typeless.application.ports import (
    HotkeyPort,
    KeyboardCapturePort,
    TextInjectorPort,
)
from typeless.domain import (
    CaptureMode,
    CaptureSession,
    InputEvent,
    InputKind,
    SessionState,
)


@dataclass(frozen=True, slots=True)
class ApplicationSnapshot:
    state: SessionState
    current_text: str
    fragment_available: bool
    error_message: str | None


SnapshotListener = Callable[[ApplicationSnapshot], None]


class TypeLessApplication:
    """Expone los casos de uso sin depender de una interfaz concreta."""

    def __init__(
        self,
        session: CaptureSession,
        capture: KeyboardCapturePort,
        injector: TextInjectorPort,
        hotkey: HotkeyPort,
    ) -> None:
        self._session = session
        self._capture = capture
        self._injector = injector
        self._hotkey = hotkey
        self._fragment: str | None = None
        self._error_message: str | None = None
        self._listeners: list[SnapshotListener] = []
        self._lock = RLock()

    @property
    def shortcut(self) -> str:
        return self._hotkey.shortcut

    @property
    def snapshot(self) -> ApplicationSnapshot:
        with self._lock:
            return self._snapshot_unlocked()

    def add_listener(self, listener: SnapshotListener) -> None:
        with self._lock:
            self._listeners.append(listener)
            snapshot = self._snapshot_unlocked()
        listener(snapshot)

    def start_services(self) -> None:
        try:
            self._hotkey.start(self.request_injection, self._handle_hotkey_error)
        except Exception:
            self._set_error("No fue posible registrar el atajo global.")

    def start_capture(self, mode: CaptureMode = CaptureMode.SAFE) -> None:
        with self._lock:
            self._error_message = None
            self._session.start_capture(mode)

        try:
            self._capture.start(self._handle_input_event, self._handle_capture_error)
        except Exception:
            with self._lock:
                self._session.fail()
                self._error_message = "No fue posible iniciar la captura."
            self._notify()
            return

        self._notify()

    def stop_capture(self) -> None:
        try:
            self._capture.stop()
        except Exception:
            self._set_error("No fue posible detener la captura de forma controlada.")
            return

        with self._lock:
            self._session.stop_capture()
        self._notify()

    def approve_review(self, text: str) -> None:
        with self._lock:
            self._session.replace_review_text(text)
            self._fragment = self._session.approve_review()
            self._error_message = None
        self._notify()

    def cancel(self) -> None:
        with self._lock:
            capturing = self._session.is_capturing

        if capturing:
            try:
                self._capture.stop()
            except Exception:
                self._set_error("No fue posible cancelar la captura de forma controlada.")
                return

        with self._lock:
            self._session.cancel()
            self._error_message = None
        self._notify()

    def request_injection(self) -> None:
        with self._lock:
            if self._session.state is not SessionState.IDLE or self._fragment is None:
                return
            fragment = self._fragment
            self._error_message = None
            self._session.begin_injection()
        self._notify()

        try:
            self._injector.inject(fragment)
        except Exception:
            self._set_error("No fue posible insertar el fragmento en la aplicación activa.")
            return

        with self._lock:
            self._session.finish_injection()
        self._notify()

    def shutdown(self) -> None:
        with self._lock:
            capturing = self._session.is_capturing

        if capturing:
            try:
                self._capture.stop()
            except Exception:
                pass

        try:
            self._hotkey.stop()
        except Exception:
            pass

    def reset_error(self) -> None:
        with self._lock:
            if self._session.state is not SessionState.ERROR:
                return
            self._session.reset_error()
            self._error_message = None
        self._notify()

    def _handle_input_event(self, event: InputEvent) -> None:
        with self._lock:
            if not self._session.is_capturing:
                return

            if event.kind is InputKind.CHARACTER and event.value is not None:
                self._session.record_character(event.value)
            elif event.kind is InputKind.NEWLINE:
                self._session.record_newline()
            elif event.kind is InputKind.TAB:
                self._session.record_tab()
            elif event.kind is InputKind.BACKSPACE:
                self._session.record_backspace()
            elif event.kind is InputKind.DELETE:
                self._session.record_delete()
            elif event.kind is InputKind.CURSOR_LEFT:
                self._session.move_cursor_left()
            elif event.kind is InputKind.CURSOR_RIGHT:
                self._session.move_cursor_right()
            elif event.kind is InputKind.CURSOR_UP:
                self._session.move_cursor_up()
            elif event.kind is InputKind.CURSOR_DOWN:
                self._session.move_cursor_down()
            elif event.kind is InputKind.CURSOR_HOME:
                self._session.move_cursor_home()
            elif event.kind is InputKind.CURSOR_END:
                self._session.move_cursor_end()
        self._notify()

    def _handle_capture_error(self) -> None:
        self._set_error("La captura se interrumpió de forma inesperada.")

    def _handle_hotkey_error(self) -> None:
        self._set_error("El atajo global dejó de estar disponible.")

    def _set_error(self, message: str) -> None:
        with self._lock:
            self._session.fail()
            self._error_message = message
        self._notify()

    def _notify(self) -> None:
        with self._lock:
            snapshot = self._snapshot_unlocked()
            listeners = tuple(self._listeners)
        for listener in listeners:
            listener(snapshot)

    def _snapshot_unlocked(self) -> ApplicationSnapshot:
        return ApplicationSnapshot(
            state=self._session.state,
            current_text=self._session.text,
            fragment_available=self._fragment is not None,
            error_message=self._error_message,
        )

