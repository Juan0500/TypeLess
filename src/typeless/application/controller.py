"""Coordinación de captura, biblioteca e inserción de fragmentos."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from threading import Event, RLock

from typeless.application.library import FragmentLibrary
from typeless.domain.shortcuts import (
    DuplicateShortcutError, HotkeyRegistrationError, Shortcut, ShortcutBinding,
)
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
    revision: int = 0
    shutting_down: bool = False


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
        self._service_start_lock = RLock()
        self._cleanup_in_progress = False
        self._capture_generation = 0
        self._services_requested = False
        self._closing = False
        self._shutdown_complete = False
        self._revision = 0
        self._injection_done = Event()
        self._injection_done.set()
        self._injection_suspensions = 0
        self._hotkey_generation = 0
        self._shortcut_update_in_progress = False
        self._shortcut_recording = False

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

    def remove_listener(self, listener: SnapshotListener) -> None:
        with self._lock:
            if listener in self._listeners:
                self._listeners.remove(listener)

    @contextmanager
    def suspend_injection(self):
        with self._lock:
            self._injection_suspensions += 1
        try:
            yield
        finally:
            with self._lock:
                self._injection_suspensions -= 1

    def begin_shortcut_recording(self) -> bool:
        """Libera los atajos nativos mientras el editor recibe la combinación."""
        with self._service_start_lock:
            with self._lock:
                if self._shortcut_recording:
                    return True
                self._require_library_idle()
                self._shortcut_recording = True
                self._hotkey_generation += 1
                should_stop = self._services_requested
            if not should_stop:
                return True
            try:
                self._hotkey.stop()
            except Exception:
                with self._lock:
                    self._shortcut_recording = False
                self._set_error("No fue posible pausar los atajos para registrar la combinación.")
                return False
        return True

    def finish_shortcut_recording(self) -> bool:
        """Restaura el registro global actual después de editar o cancelar."""
        with self._service_start_lock:
            with self._lock:
                if not self._shortcut_recording:
                    return not self._closing and self._session.state is SessionState.IDLE
                self._shortcut_recording = False
                if self._closing:
                    return True
                should_restart = self._services_requested and self._session.state is SessionState.IDLE
                bindings = self._bindings_for(self._fragments)
            if not should_restart:
                return True
            try:
                self._restart_hotkeys(bindings)
            except HotkeyRegistrationError as error:
                self._set_error(str(error))
                return False
            except Exception:
                self._set_error("No fue posible restaurar los atajos después de registrar la combinación.")
                return False
        return True

    def start_services(self) -> None:
        with self._service_start_lock, self.suspend_injection():
            with self._lock:
                if (
                    self._closing or self._session.state is not SessionState.IDLE
                    or self._shortcut_recording
                ):
                    return
                self._services_requested = True
            try:
                with self._lock:
                    self._load_library()
                    bindings = self._bindings_for(self._fragments)
                self._restart_hotkeys(bindings)
            except HotkeyRegistrationError as error:
                self._set_error(str(error))
                return
            except (StorageError, FragmentNotFoundError):
                self._set_error("No fue posible abrir la biblioteca protegida.")
                return
            except Exception:
                self._set_error("No fue posible registrar el atajo global.")
                return
        self._notify()

    def _load_library(self) -> None:
        if self._library is not None:
            self._fragments = self._library.summaries()
            if not any(item.identifier == self._selected_fragment_id for item in self._fragments):
                self._selected_fragment_id = None

    @staticmethod
    def _bindings_for(fragments: tuple[FragmentSummary, ...]) -> tuple[ShortcutBinding, ...]:
        return tuple(sorted(
            (ShortcutBinding(item.identifier, item.shortcut) for item in fragments if item.shortcut is not None),
            key=lambda binding: str(binding.shortcut),
        ))

    def _restart_hotkeys(self, bindings: tuple[ShortcutBinding, ...]) -> None:
        with self._lock:
            self._ensure_open()
            self._hotkey_generation += 1
            generation = self._hotkey_generation
        self._hotkey.stop()
        self._hotkey.configure(bindings, lambda binding: self.request_injection(binding, generation))
        self._hotkey.start(
            lambda: self.request_injection(generation=generation),
            lambda: self._handle_hotkey_error(generation),
        )

    def refresh_library(self) -> None:
        if self._library is None or self._closing:
            return
        if self._services_requested:
            self.start_services()
            return
        try:
            with self._lock:
                self._load_library()
        except (StorageError, FragmentNotFoundError):
            self._set_error("No fue posible abrir la biblioteca protegida.")
            return
        self._notify()

    def start_capture(self, mode: CaptureMode = CaptureMode.SAFE) -> None:
        with self._service_start_lock:
            self._start_capture(mode)

    def _start_capture(self, mode: CaptureMode) -> None:
        with self._lock:
            self._ensure_open()
            self._error_message = None
            self._notice_message = None
            self._session.start_capture(mode)
            self._capture_generation += 1
            generation = self._capture_generation

        try:
            self._capture.start(
                lambda event: self._handle_input_event(event, generation),
                lambda: self._handle_capture_error(generation),
            )
        except Exception:
            self._set_error("No fue posible iniciar la captura.")
            return
        with self._lock:
            obsolete = self._closing or generation != self._capture_generation
        if obsolete:
            try:
                self._capture.stop()
            except Exception:
                self._set_error("No fue posible liberar la captura interrumpida.")
        self._notify()

    def stop_capture(self) -> None:
        with self._lock:
            self._ensure_open()
            if not self._session.is_capturing:
                raise InvalidTransitionError("No hay una captura activa para detener.")
            generation = self._capture_generation
        try:
            self._capture.stop()
        except Exception:
            self._set_error("No fue posible detener la captura de forma controlada.")
            return

        with self._lock:
            if generation == self._capture_generation and self._session.is_capturing:
                self._session.stop_capture()
                self._capture_generation += 1
        self._notify()

    def approve_review(self, text: str, title: str = "Fragmento") -> None:
        with self._lock:
            self._ensure_open()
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
        self._change_shortcut(identifier, None, delete=True)

    def assign_shortcut(self, identifier: str, combination: str | None) -> bool:
        shortcut = Shortcut.parse(combination) if combination is not None else None
        return self._change_shortcut(identifier, shortcut)

    def _restore_hotkeys(self, bindings: tuple[ShortcutBinding, ...]) -> bool:
        try:
            self._restart_hotkeys(bindings)
            return True
        except Exception:
            self._set_error("No fue posible restaurar los atajos. Restablece antes de continuar.")
            return False

    def _change_shortcut(self, identifier: str, shortcut: Shortcut | None, delete: bool = False) -> bool:
        with self._service_start_lock:
            with self._lock:
                self._require_library_idle()
                summary = next((item for item in self._fragments if item.identifier == identifier), None)
                if summary is None:
                    raise FragmentNotFoundError()
                if shortcut is not None and any(
                    item.identifier != identifier and item.shortcut == shortcut for item in self._fragments
                ):
                    raise DuplicateShortcutError()
                if not delete and summary.shortcut == shortcut:
                    return True
                candidate = tuple(
                    replace(item, shortcut=shortcut) if item.identifier == identifier else item
                    for item in self._fragments if not (delete and item.identifier == identifier)
                )
                previous_bindings = self._bindings_for(self._fragments)
                candidate_bindings = self._bindings_for(candidate)
                reconfigure = self._services_requested and previous_bindings != candidate_bindings
                self._shortcut_update_in_progress = True
            try:
                if reconfigure:
                    try:
                        self._restart_hotkeys(candidate_bindings)
                    except Exception as error:
                        restored = self._restore_hotkeys(previous_bindings)
                        with self._lock:
                            if restored and not self._closing and self._session.state is SessionState.IDLE:
                                self._notice_message = (
                                    str(error) if isinstance(error, HotkeyRegistrationError)
                                    else "No fue posible registrar la configuración solicitada."
                                ) + " No se guardó el cambio; se restauraron los atajos anteriores."
                        return False
                try:
                    with self._lock:
                        self._ensure_open()
                        if self._session.state is not SessionState.IDLE:
                            raise InvalidTransitionError("Los atajos no están disponibles.")
                        if delete:
                            self._library.delete(identifier)
                            self._fragments = candidate
                            if self._selected_fragment_id == identifier:
                                self._selected_fragment_id = None
                            self._notice_message = "Fragmento y atajo eliminados de la biblioteca."
                        else:
                            updated = self._library.assign_shortcut(
                                identifier, str(shortcut) if shortcut is not None else None,
                            )
                            self._remember_summary(updated)
                            self._notice_message = "Atajo guardado." if shortcut else "Asociación de atajo eliminada."
                except (StorageError, FragmentNotFoundError, InvalidTransitionError, DuplicateShortcutError):
                    if reconfigure:
                        self._restore_hotkeys(previous_bindings)
                    self._set_error("No fue posible guardar el cambio en la biblioteca protegida.")
                    return False
                return True
            finally:
                with self._lock:
                    self._shortcut_update_in_progress = False
                self._notify()

    def _require_library_idle(self) -> None:
        self._ensure_open()
        if (
            self._session.state is not SessionState.IDLE or self._shortcut_update_in_progress
            or self._shortcut_recording
        ):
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
            self._ensure_open()
            capturing = self._session.is_capturing
            generation = self._capture_generation

        if capturing:
            try:
                self._capture.stop()
            except Exception:
                self._set_error("No fue posible cancelar la captura de forma controlada.")
                return

        with self._lock:
            if generation == self._capture_generation and self._session.state is not SessionState.ERROR:
                self._session.cancel()
                self._capture_generation += 1
                self._error_message = None
        self._notify()

    def request_injection(self, binding: ShortcutBinding | None = None, generation: int | None = None) -> None:
        with self._lock:
            if (
                self._closing or self._injection_suspensions or self._shortcut_update_in_progress
                or self._shortcut_recording
                or (generation is not None and generation != self._hotkey_generation)
                or not self._injection_done.is_set()
                or self._session.state is not SessionState.IDLE
            ):
                return
            if self._library is not None:
                identifier = binding.fragment_id if binding is not None else self._selected_fragment_id
                if identifier is None:
                    return
                try:
                    stored = self._library.get(identifier)
                    if binding is not None and stored.summary.shortcut != binding.shortcut:
                        return
                    fragment = stored.text
                except (StorageError, FragmentNotFoundError):
                    self._session.fail()
                    self._error_message = "No fue posible recuperar el fragmento protegido."
                    fragment = None
            else:
                if binding is not None:
                    return
                fragment = self._fragment
            if fragment is not None:
                self._error_message = None
                self._session.begin_injection()
                injection_done = Event()
                self._injection_done = injection_done
        self._notify()
        if fragment is None:
            return

        try:
            with self._lock:
                if self._closing or self._session.state is not SessionState.INJECTING:
                    return
            try:
                self._injector.inject(fragment)
            except Exception:
                self._set_error("No fue posible insertar el fragmento en la aplicación activa.")
                return
            with self._lock:
                if not self._closing and self._session.state is SessionState.INJECTING:
                    self._session.finish_injection()
            self._notify()
        finally:
            injection_done.set()

    def shutdown(self) -> bool:
        with self._lock:
            if self._shutdown_complete:
                return True
            self._closing = True
            self._hotkey_generation += 1
            self._capture_generation += 1
            self._fragment = None
            self._selected_fragment_id = None
            self._fragments = ()
            self._shortcut_recording = False
            self._session.fail()
            self._error_message = None
            self._notice_message = "Cerrando la aplicación..."
        self._notify()
        stopped = True
        try:
            with self._service_start_lock:
                self._capture.stop()
        except Exception:
            stopped = False
        try:
            self._hotkey.stop()
        except Exception:
            stopped = False
        stopped = self._injection_done.wait(timeout=2) and stopped
        with self._lock:
            if stopped:
                self._session.reset_error()
                self._error_message = None
                self._notice_message = None
                self._shutdown_complete = True
            else:
                self._error_message = "Quedan operaciones activas. Vuelve a intentar cerrar la aplicación."
                self._notice_message = None
        self._notify()
        if stopped:
            with self._lock:
                self._listeners.clear()
        return stopped

    def reset_error(self) -> None:
        with self._lock:
            if (
                self._closing or self._cleanup_in_progress or self._shortcut_update_in_progress
                or self._shortcut_recording
                or not self._injection_done.is_set()
                or self._session.state is not SessionState.ERROR
            ):
                return
        try:
            self._capture.stop()
        except Exception:
            self._set_error("No fue posible liberar la captura. Intenta restablecer nuevamente.")
            return
        with self._lock:
            self._session.reset_error()
            self._error_message = None
            retry_hotkey = self._services_requested
        self._notify()
        if retry_hotkey:
            self.start_services()
        else:
            self.refresh_library()

    def _handle_input_event(self, event: InputEvent, generation: int) -> None:
        with self._lock:
            if self._closing or generation != self._capture_generation or not self._session.is_capturing:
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

    def _handle_capture_error(self, generation: int) -> None:
        self._set_error("La captura se interrumpió de forma inesperada.", generation)

    def _handle_hotkey_error(self, generation: int | None = None) -> None:
        self._set_error("El atajo global dejó de estar disponible.", hotkey_generation=generation)

    def _set_error(self, message: str, generation: int | None = None, hotkey_generation: int | None = None) -> None:
        with self._lock:
            if (
                self._closing or (generation is not None and generation != self._capture_generation)
                or (hotkey_generation is not None and hotkey_generation != self._hotkey_generation)
            ):
                return
            self._capture_generation += 1
            self._session.fail()
            self._error_message = message
            self._notice_message = None
            self._cleanup_in_progress = True
        try:
            self._capture.stop()
        except Exception:
            with self._lock:
                self._error_message = "No fue posible liberar la captura. Restablece antes de continuar."
        finally:
            with self._lock:
                self._cleanup_in_progress = False
        self._notify()

    def _ensure_open(self) -> None:
        if self._closing:
            raise InvalidTransitionError("La aplicación se está cerrando.")

    def _notify(self) -> None:
        with self._lock:
            self._revision += 1
            snapshot = self._snapshot_unlocked()
            listeners = tuple(self._listeners)
        for listener in listeners:
            try:
                listener(snapshot)
            except Exception:
                self.remove_listener(listener)
                self._set_error("No fue posible actualizar el estado visible.")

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
            revision=self._revision,
            shutting_down=self._closing,
        )

