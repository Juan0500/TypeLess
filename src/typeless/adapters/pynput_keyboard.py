"""Adaptadores de teclado basados en pynput para Windows."""

from __future__ import annotations

from queue import SimpleQueue
from threading import Lock, Thread, current_thread
from typing import Any

from pynput import keyboard

from typeless.application.ports import ActionHandler, ErrorHandler, EventHandler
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

_HOTKEY_CTRL_KEYS = {
    keyboard.Key.ctrl,
    keyboard.Key.ctrl_l,
    keyboard.Key.ctrl_r,
}

_HOTKEY_ALT_KEYS = {
    keyboard.Key.alt,
    keyboard.Key.alt_l,
    keyboard.Key.alt_r,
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
        self._lock = Lock()

    def start(self, on_event: EventHandler, on_error: ErrorHandler) -> None:
        with self._lock:
            if self._listener is not None:
                raise RuntimeError("La captura ya está activa.")

            event_queue: SimpleQueue[InputEvent | object] = SimpleQueue()
            self._event_queue = event_queue
            self._modifiers.clear()
            self._worker = Thread(
                target=self._dispatch_events,
                args=(event_queue, on_event, on_error),
                name="typeless-capture-dispatch",
                daemon=True,
            )
            self._listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release,
                suppress=False,
            )
            worker = self._worker
            listener = self._listener

        worker.start()
        listener.start()

    def stop(self) -> None:
        with self._lock:
            listener = self._listener
            worker = self._worker
            event_queue = self._event_queue
            self._listener = None
            self._worker = None
            self._event_queue = None
            self._modifiers.clear()

        if listener is not None:
            listener.stop()
            listener.join(timeout=2)
        if event_queue is not None:
            event_queue.put(_QUEUE_STOP)
        if worker is not None and worker is not current_thread():
            worker.join(timeout=2)

    def _on_press(self, key: Any, injected: bool = False) -> None:
        if injected:
            return
        if key in _BLOCKING_MODIFIERS:
            self._modifiers.add(key)
            return

        event = key_to_event(key, self._modifiers)
        event_queue = self._event_queue
        if event is not None and event_queue is not None:
            event_queue.put(event)

    def _on_release(self, key: Any, injected: bool = False) -> None:
        if not injected:
            self._modifiers.discard(key)

    def _dispatch_events(
        self,
        event_queue: SimpleQueue[InputEvent | object],
        on_event: EventHandler,
        on_error: ErrorHandler,
    ) -> None:
        while True:
            event = event_queue.get()
            if event is _QUEUE_STOP:
                return
            try:
                on_event(event)
            except Exception:
                with self._lock:
                    listener = self._listener
                    self._listener = None
                    self._worker = None
                    self._event_queue = None
                    self._modifiers.clear()
                if listener is not None:
                    listener.stop()
                on_error()
                return


class PynputTextInjector:
    """Inserta texto conservando saltos de línea y tabulaciones."""

    def __init__(self, controller: Any | None = None) -> None:
        self._controller = controller or keyboard.Controller()

    def inject(self, text: str) -> None:
        chunk: list[str] = []
        for character in text:
            if character not in {"\n", "\t"}:
                chunk.append(character)
                continue

            self._type_chunk(chunk)
            key = keyboard.Key.enter if character == "\n" else keyboard.Key.tab
            self._controller.press(key)
            self._controller.release(key)

        self._type_chunk(chunk)

    def _type_chunk(self, chunk: list[str]) -> None:
        if chunk:
            self._controller.type("".join(chunk))
            chunk.clear()


class PynputGlobalHotkey:
    """Mantiene un único atajo activo mientras la aplicación está abierta."""

    def __init__(self, shortcut: str = "Ctrl+Alt+T") -> None:
        self._shortcut = shortcut
        self._listener: keyboard.Listener | None = None
        self._worker: Thread | None = None
        self._queue: SimpleQueue[bool | object] | None = None
        self._pressed: set[Any] = set()
        self._armed = False
        self._lock = Lock()

    @property
    def shortcut(self) -> str:
        return self._shortcut

    def start(self, on_activate: ActionHandler, on_error: ErrorHandler) -> None:
        with self._lock:
            if self._listener is not None:
                return
            activation_queue: SimpleQueue[bool | object] = SimpleQueue()
            self._queue = activation_queue
            self._pressed.clear()
            self._armed = False
            self._worker = Thread(
                target=self._dispatch_activations,
                args=(activation_queue, on_activate, on_error),
                name="typeless-hotkey-dispatch",
                daemon=True,
            )
            self._listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release,
                suppress=False,
            )
            worker = self._worker
            listener = self._listener

        worker.start()
        listener.start()

    def stop(self) -> None:
        with self._lock:
            listener = self._listener
            worker = self._worker
            activation_queue = self._queue
            self._listener = None
            self._worker = None
            self._queue = None
            self._pressed.clear()
            self._armed = False

        if listener is not None:
            listener.stop()
            listener.join(timeout=2)
        if activation_queue is not None:
            activation_queue.put(_QUEUE_STOP)
        if worker is not None and worker is not current_thread():
            worker.join(timeout=2)

    def _on_press(self, key: Any, injected: bool = False) -> None:
        if injected:
            return
        with self._lock:
            self._pressed.add(key)
            if self._shortcut_is_pressed():
                self._armed = True

    def _on_release(self, key: Any, injected: bool = False) -> None:
        if injected:
            return
        with self._lock:
            self._pressed.discard(key)
            if self._armed and not any(
                self._is_shortcut_component(pressed_key)
                for pressed_key in self._pressed
            ):
                self._armed = False
                activation_queue = self._queue
            else:
                activation_queue = None
        if activation_queue is not None:
            activation_queue.put(True)

    def _shortcut_is_pressed(self) -> bool:
        has_ctrl = any(key in _HOTKEY_CTRL_KEYS for key in self._pressed)
        has_alt = any(key in _HOTKEY_ALT_KEYS for key in self._pressed)
        has_t = any(self._is_trigger_key(key) for key in self._pressed)
        return has_ctrl and has_alt and has_t

    @staticmethod
    def _is_trigger_key(key: Any) -> bool:
        character = getattr(key, "char", None)
        return isinstance(character, str) and character.lower() == "t"

    @classmethod
    def _is_shortcut_component(cls, key: Any) -> bool:
        return (
            key in _HOTKEY_CTRL_KEYS
            or key in _HOTKEY_ALT_KEYS
            or cls._is_trigger_key(key)
        )

    def _dispatch_activations(
        self,
        activation_queue: SimpleQueue[bool | object],
        on_activate: ActionHandler,
        on_error: ErrorHandler,
    ) -> None:
        while True:
            item = activation_queue.get()
            if item is _QUEUE_STOP:
                return
            try:
                on_activate()
            except Exception:
                on_error()

