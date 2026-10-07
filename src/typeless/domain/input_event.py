"""Eventos normalizados admitidos por el núcleo de TypeLess."""

from dataclasses import dataclass
from enum import Enum, auto


class InputKind(Enum):
    CHARACTER = auto()
    NEWLINE = auto()
    TAB = auto()
    BACKSPACE = auto()
    DELETE = auto()
    CURSOR_LEFT = auto()
    CURSOR_RIGHT = auto()
    CURSOR_UP = auto()
    CURSOR_DOWN = auto()
    CURSOR_HOME = auto()
    CURSOR_END = auto()


@dataclass(frozen=True, slots=True)
class InputEvent:
    kind: InputKind
    value: str | None = None

    @classmethod
    def character(cls, value: str) -> "InputEvent":
        if len(value) != 1 or not value.isprintable():
            raise ValueError("Se requiere un único carácter imprimible.")
        return cls(InputKind.CHARACTER, value)

