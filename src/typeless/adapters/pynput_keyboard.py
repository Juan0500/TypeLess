"""Adaptadores de teclado basados en pynput para Windows."""

from __future__ import annotations

from queue import Empty, SimpleQueue
from threading import Event, Lock, Thread, current_thread
from typing import Any

from pynput import keyboard

from typeless.application.ports import ErrorHandler, EventHandler
from typeless.domain import InputEvent, InputKind


_QUEUE_STOP = object()

_BLOCKING_MODIFIERS = {
    keyboard.Key.alt,
    keyboard.Key.alt_gr,
    keyboard.Key.alt_l,
    keyboard.Key.alt_r,
    keyboard.Key.ctrl,
    keyboard.Key.ctrl_l,
    keyboard.Key.ctrl_r,
    keyboard.Key.cmd,
    keyboard.Key.cmd_l,
    keyboard.Key.cmd_r,
}

def key_to_event(key: Any, modifiers: set[Any]) -> InputEvent | None:
    """Convierte una tecla física admitida en un evento de dominio."""
    if modifiers:
        return None
    if key is keyboard.Key.enter:
        return InputEvent(InputKind.NEWLINE)
    if key is keyboard.Key.tab:
        return InputEvent(InputKind.TAB)
    if key is keyboard.Key.backspace:
        return InputEvent(InputKind.BACKSPACE)
    if key is keyboard.Key.space:
        return InputEvent.character(" ")
    if key is keyboard.Key.delete:
        return InputEvent(InputKind.DELETE)
    if key is keyboard.Key.left:
        return InputEvent(InputKind.CURSOR_LEFT)
    if key is keyboard.Key.right:
        return InputEvent(InputKind.CURSOR_RIGHT)
    if key is keyboard.Key.up:
        return InputEvent(InputKind.CURSOR_UP)
    if key is keyboard.Key.down:
        return InputEvent(InputKind.CURSOR_DOWN)
    if key is keyboard.Key.home:
        return InputEvent(InputKind.CURSOR_HOME)
    if key is keyboard.Key.end:
        return InputEvent(InputKind.CURSOR_END)

    character = getattr(key, "char", None)
    if character and len(character) == 1 and character.isprintable():
        return InputEvent.character(character)
    return None


class PynputKeyboardCapture:
    """Crea un listener nuevo para cada sesión y descarta eventos inyectados."""

    def __init__(self) -> None:
        self._listener: keyboard.Listener | None = None
        self._worker: Thread | None = None
        self._event_queue: SimpleQueue[InputEvent | object] | None = None
        self._modifiers: set[Any] = set()
        self._generation = 0
        self._accepting = False
        self._callback_failed = Event()
        self._lock = Lock()

    def start(self, on_event: EventHandler, on_error: ErrorHandler) -> None:
        with self._lock:
            if self._listener is not None or self._worker is not None:
                raise RuntimeError("La captura ya está activa.")

            self._generation += 1
            generation = self._generation
            event_queue: SimpleQueue[InputEvent | object] = SimpleQueue()
            self._event_queue = event_queue
            self._modifiers.clear()
            self._callback_failed = Event()
            self._accepting = True
            try:
                self._listener = keyboard.Listener(
                    on_press=lambda key, injected=False: self._on_press(key, injected, generation),
                    on_release=lambda key, injected=False: self._on_release(key, injected, generation),
                    suppress=False,
                )
            except Exception:
                self._accepting = False
                self._event_queue = None
                raise RuntimeError("No fue posible preparar la captura.") from None
            self._worker = Thread(
                target=self._dispatch_events,
                args=(event_queue, on_event, on_error, generation, self._callback_failed),
                name="typeless-capture-dispatch",
                daemon=True,
            )
            worker = self._worker
            listener = self._listener

        try:
            listener.start()
            worker.start()
        except Exception:
            self.stop()
            raise RuntimeError("No fue posible iniciar la captura.") from None

    def stop(self) -> None:
        with self._lock:
            listener = self._listener
            worker = self._worker
            event_queue = self._event_queue
            self._accepting = False

        failed = False
        if listener is not None:
            try:
                listener.stop()
                if listener.ident is not None:
                    listener.join(timeout=2)
            except Exception:
                failed = True
        if event_queue is not None:
            event_queue.put(_QUEUE_STOP)
        if worker is not None and worker is not current_thread() and worker.ident is not None:
            worker.join(timeout=2)

        with self._lock:
            listener_alive = listener is not None and listener.is_alive()
            worker_alive = worker is not None and worker is not current_thread() and worker.is_alive()
            if (
                not listener_alive and not worker_alive
                and self._listener is listener and self._worker is worker
            ):
                self._listener = None
                self._worker = None
                self._event_queue = None
                self._modifiers.clear()
        if failed or listener_alive or worker_alive:
            raise RuntimeError("La captura no se detuvo de forma controlada.") from None

    def _on_press(self, key: Any, injected: bool = False, generation: int | None = None) -> None:
        if injected:
            return
        with self._lock:
            if generation is not None and (generation != self._generation or not self._accepting):
                return
            try:
                if key in _BLOCKING_MODIFIERS:
                    self._modifiers.add(key)
                    return
                event = key_to_event(key, self._modifiers)
                if event is not None and self._event_queue is not None:
                    self._event_queue.put(event)
            except Exception:
                self._callback_failed.set()

    def _on_release(self, key: Any, injected: bool = False, generation: int | None = None) -> None:
        if injected:
            return
        with self._lock:
            if generation is not None and (generation != self._generation or not self._accepting):
                return
            try:
                self._modifiers.discard(key)
            except Exception:
                self._callback_failed.set()

    def _dispatch_events(
        self,
        event_queue: SimpleQueue[InputEvent | object],
        on_event: EventHandler,
        on_error: ErrorHandler,
        generation: int,
        callback_failed: Event,
    ) -> None:
        while True:
            if callback_failed.is_set():
                self._report_failure(generation, on_error)
                return
            try:
                event = event_queue.get(timeout=0.05)
            except Empty:
                with self._lock:
                    interrupted = (
                        generation == self._generation and self._accepting
                        and self._listener is not None and not self._listener.is_alive()
                    )
                if interrupted:
                    self._report_failure(generation, on_error)
                    return
                continue
            if event is _QUEUE_STOP:
                return
            try:
                on_event(event)
            except Exception:
                self._report_failure(generation, on_error)
                return

    def _report_failure(self, generation: int, on_error: ErrorHandler) -> None:
        with self._lock:
            if generation != self._generation:
                return
            self._accepting = False
            listener = self._listener
        if listener is not None:
            try:
                listener.stop()
            except Exception:
                pass
        try:
            on_error()
        except Exception:
            pass

