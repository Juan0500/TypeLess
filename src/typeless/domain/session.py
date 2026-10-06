"""Máquina de estados de una sesión de captura de TypeLess.

Este módulo no conoce pynput, Qt, SQLite ni la API de Windows. Esa separación
permite verificar las reglas centrales sin capturar entradas reales.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto


class SessionState(Enum):
    """Estados observables de la sesión."""

    IDLE = auto()
    CAPTURING_SAFE = auto()
    CAPTURING_TOTAL = auto()
    REVIEWING = auto()
    INJECTING = auto()
    ERROR = auto()


class CaptureMode(Enum):
    """Modo elegido explícitamente para una única captura."""

    SAFE = auto()
    TOTAL_CONTROL = auto()


class InvalidTransitionError(RuntimeError):
    """Indica que una acción no está permitida desde el estado actual."""


class EmptyCaptureError(ValueError):
    """Indica que se intentó aprobar un fragmento vacío."""


@dataclass(slots=True)
class CaptureSession:
    """Mantiene el estado y el buffer normalizado de una sesión."""

    state: SessionState = SessionState.IDLE
    _buffer: list[str] = field(default_factory=list, repr=False)

    @property
    def text(self) -> str:
        """Devuelve el contenido actual sin exponer la lista interna."""
        return "".join(self._buffer)

    @property
    def is_capturing(self) -> bool:
        return self.state in {
            SessionState.CAPTURING_SAFE,
            SessionState.CAPTURING_TOTAL,
        }

    def start_capture(self, mode: CaptureMode = CaptureMode.SAFE) -> None:
        """Inicia una captura nueva y descarta cualquier buffer anterior."""
        self._require_state(SessionState.IDLE)
        self._buffer.clear()
        self.state = (
            SessionState.CAPTURING_SAFE
            if mode is CaptureMode.SAFE
            else SessionState.CAPTURING_TOTAL
        )

    def record_character(self, character: str) -> None:
        """Registra un único carácter imprimible durante una captura."""
        self._require_capturing()
        if len(character) != 1 or not character.isprintable():
            raise ValueError("Se requiere un único carácter imprimible.")
        self._buffer.append(character)

    def record_newline(self) -> None:
        self._require_capturing()
        self._buffer.append("\n")

    def record_tab(self) -> None:
        self._require_capturing()
        self._buffer.append("\t")

    def record_backspace(self) -> None:
        self._require_capturing()
        if self._buffer:
            self._buffer.pop()

    def stop_capture(self) -> str:
        """Finaliza la captura y abre la revisión del texto resultante."""
        self._require_capturing()
        self.state = SessionState.REVIEWING
        return self.text

    def approve_review(self) -> str:
        """Aprueba el texto y restablece siempre el modo seguro implícito."""
        self._require_state(SessionState.REVIEWING)
        fragment = self.text
        if not fragment:
            raise EmptyCaptureError("No se puede aprobar un fragmento vacío.")
        self._return_to_idle()
        return fragment

    def replace_review_text(self, text: str) -> None:
        """Sustituye el contenido durante la revisión previa."""
        self._require_state(SessionState.REVIEWING)
        self._buffer = list(text)

    def cancel(self) -> None:
        """Cancela una captura o revisión sin producir un fragmento."""
        if not self.is_capturing and self.state is not SessionState.REVIEWING:
            raise InvalidTransitionError(
                f"No se puede cancelar desde {self.state.name}."
            )
        self._return_to_idle()

    def begin_injection(self) -> None:
        """Marca una inyección para impedir que se confunda con captura."""
        self._require_state(SessionState.IDLE)
        self.state = SessionState.INJECTING

    def finish_injection(self) -> None:
        self._require_state(SessionState.INJECTING)
        self.state = SessionState.IDLE

    def fail(self) -> None:
        """Entra en un estado controlado de error y elimina el buffer volátil."""
        self._buffer.clear()
        self.state = SessionState.ERROR

    def reset_error(self) -> None:
        self._require_state(SessionState.ERROR)
        self.state = SessionState.IDLE

    def _return_to_idle(self) -> None:
        self._buffer.clear()
        self.state = SessionState.IDLE

    def _require_capturing(self) -> None:
        if not self.is_capturing:
            raise InvalidTransitionError(
                f"La sesión no está capturando; estado actual: {self.state.name}."
            )

    def _require_state(self, expected: SessionState) -> None:
        if self.state is not expected:
            raise InvalidTransitionError(
                f"Se esperaba {expected.name}; estado actual: {self.state.name}."
            )

