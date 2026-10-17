"""Coordinación de captura, biblioteca e inserción de fragmentos."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from threading import RLock

from typeless.application.library import FragmentLibrary
from typeless.domain.fragments import (
    FragmentNotFoundError,
    FragmentSummary,
    FragmentValidationError,
    SensitiveContentError,
    StorageError,
    StoredFragment,
)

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
    InvalidTransitionError,
    SessionState,
)


@dataclass(frozen=True, slots=True)
class ApplicationSnapshot:
    state: SessionState
    current_text: str = field(repr=False)
    fragment_available: bool
    error_message: str | None
    review_mode: CaptureMode
    persistent_storage: bool
    fragments: tuple[FragmentSummary, ...]
    selected_fragment_id: str | None
    notice_message: str | None


SnapshotListener = Callable[[ApplicationSnapshot], None]


class TypeLessApplication:
    """Expone los casos de uso sin depender de una interfaz concreta."""

    def __init__(
        self,
        session: CaptureSession,
        capture: KeyboardCapturePort,
        injector: TextInjectorPort,
        hotkey: HotkeyPort,
        library: FragmentLibrary | None = None,
    ) -> None:
        self._session = session
        self._capture = capture
        self._injector = injector
        self._hotkey = hotkey
        self._library = library
        self._fragments: tuple[FragmentSummary, ...] = ()
        self._selected_fragment_id: str | None = None
        self._fragment: str | None = None
        self._error_message: str | None = None
        self._notice_message: str | None = None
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
            return
        self.refresh_library()

    def refresh_library(self) -> None:
        if self._library is None:
            return
        try:
            with self._lock:
                self._fragments = self._library.summaries()
                if not any(item.identifier == self._selected_fragment_id for item in self._fragments):
                    self._selected_fragment_id = None
        except (StorageError, FragmentNotFoundError):
            self._set_error("No fue posible abrir la biblioteca protegida.")
            return
        self._notify()

    def start_capture(self, mode: CaptureMode = CaptureMode.SAFE) -> None:
        with self._lock:
            self._error_message = None
            self._notice_message = None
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

    def approve_review(self, text: str, title: str = "Fragmento") -> None:
        with self._lock:
            self._session.replace_review_text(text)
            if self._library is None:
                self._fragment = self._session.approve_review()
                self._error_message = None
            else:
                try:
                    saved = self._library.save(title, text, self._session.mode)
                except SensitiveContentError as error:
                    self._session.cancel()
                    self._notice_message = self._filter_notice(error)
                except StorageError:
                    self._session.fail()
                    self._error_message = "No fue posible guardar el fragmento protegido."
                else:
                    self._session.approve_review()
                    self._remember_summary(saved.summary)
                    self._selected_fragment_id = saved.summary.identifier
                    self._error_message = None
                    self._notice_message = "Fragmento guardado con protección local."
        self._notify()

    def select_fragment(self, identifier: str) -> None:
        with self._lock:
            self._require_library_idle()
            if not any(item.identifier == identifier for item in self._fragments):
                raise FragmentNotFoundError()
            self._selected_fragment_id = identifier
            self._notice_message = None
        self._notify()

    def read_fragment(self, identifier: str) -> StoredFragment | None:
        with self._lock:
            self._require_library_idle()
            try:
                return self._library.get(identifier)
            except (StorageError, FragmentNotFoundError):
                self._session.fail()
                self._error_message = "No fue posible leer el fragmento protegido."
        self._notify()
        return None

    def update_fragment(
        self, identifier: str, title: str, text: str,
        mode: CaptureMode = CaptureMode.SAFE,
    ) -> bool:
        saved = None
        with self._lock:
            self._require_library_idle()
            try:
                saved = self._library.save(title, text, mode, identifier)
            except SensitiveContentError as error:
                self._notice_message = self._filter_notice(error)
            except (StorageError, FragmentNotFoundError):
                self._session.fail()
                self._error_message = "No fue posible actualizar el fragmento protegido."
            else:
                self._remember_summary(saved.summary)
                self._notice_message = "Cambios guardados con protección local."
        self._notify()
        return saved is not None

    def delete_fragment(self, identifier: str) -> None:
        with self._lock:
            self._require_library_idle()
            try:
                self._library.delete(identifier)
            except (StorageError, FragmentNotFoundError):
                self._session.fail()
                self._error_message = "No fue posible eliminar el fragmento."
            else:
                self._fragments = tuple(item for item in self._fragments if item.identifier != identifier)
                if self._selected_fragment_id == identifier:
                    self._selected_fragment_id = None
                self._notice_message = "Fragmento eliminado de la biblioteca."
        self._notify()

    def _require_library_idle(self) -> None:
        if self._session.state is not SessionState.IDLE:
            raise InvalidTransitionError("La biblioteca solo puede modificarse en estado inactivo.")
        if self._library is None:
            raise FragmentValidationError("La biblioteca protegida no está disponible.")

    def _remember_summary(self, summary: FragmentSummary) -> None:
        remaining = [item for item in self._fragments if item.identifier != summary.identifier]
        self._fragments = tuple(sorted([summary, *remaining], key=lambda item: item.updated_at, reverse=True))

    @staticmethod
    def _filter_notice(error: SensitiveContentError) -> str:
        return "Contenido descartado por el filtro preventivo: " + ", ".join(error.categories) + "."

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
            if self._session.state is not SessionState.IDLE:
                return
            if self._library is not None:
                if self._selected_fragment_id is None:
                    return
                try:
                    fragment = self._library.get(self._selected_fragment_id).text
                except (StorageError, FragmentNotFoundError):
                    self._session.fail()
                    self._error_message = "No fue posible recuperar el fragmento protegido."
                    fragment = None
            else:
                fragment = self._fragment
            if fragment is not None:
                self._error_message = None
                self._session.begin_injection()
        self._notify()
        if fragment is None:
            return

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
        self.refresh_library()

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
            fragment_available=(
                self._selected_fragment_id is not None
                if self._library is not None else self._fragment is not None
            ),
            error_message=self._error_message,
            review_mode=self._session.mode,
            persistent_storage=self._library is not None,
            fragments=self._fragments,
            selected_fragment_id=self._selected_fragment_id,
            notice_message=self._notice_message,
        )

