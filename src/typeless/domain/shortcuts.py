"""Combinaciones admitidas para reutilizar fragmentos sin capturar entradas."""

from dataclasses import dataclass


class ShortcutValidationError(ValueError):
    pass


class DuplicateShortcutError(ShortcutValidationError):
    def __init__(self) -> None:
        super().__init__("Ese atajo ya está asociado a otro fragmento.")


class HotkeyRegistrationError(RuntimeError):
    def __init__(self, combination: str) -> None:
        self.combination = combination
        super().__init__(f"No se pudo reservar {combination}. Puede estar ocupado por otra aplicación.")


_KEYS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") | {
    f"F{number}" for number in range(1, 12)
}
_ALIASES = {"CONTROL": "CTRL", "MAYUS": "SHIFT", "MAYÚS": "SHIFT"}


@dataclass(frozen=True, slots=True)
class Shortcut:
    """Ctrl+Shift y una tecla alfanumérica o F1–F11, en formato canónico."""

    key: str

    def __post_init__(self) -> None:
        if not isinstance(self.key, str) or self.key not in _KEYS:
            raise ShortcutValidationError("Usa Ctrl+Shift y una letra, un número o F1 a F11.")

    @classmethod
    def parse(cls, value: str) -> "Shortcut":
        if not isinstance(value, str):
            raise ShortcutValidationError("Se requiere una combinación de teclas.")
        parts = [_ALIASES.get(part.strip().upper(), part.strip().upper()) for part in value.split("+")]
        if len(parts) != 3 or len(set(parts)) != 3 or "CTRL" not in parts or "SHIFT" not in parts:
            raise ShortcutValidationError("Usa Ctrl+Shift y una letra, un número o F1 a F11. F8 sin modificadores está reservado.")
        return cls(next(part for part in parts if part not in {"CTRL", "SHIFT"}))

    def __str__(self) -> str:
        return f"Ctrl+Shift+{self.key}"


@dataclass(frozen=True, slots=True)
class ShortcutBinding:
    fragment_id: str
    shortcut: Shortcut

    def __post_init__(self) -> None:
        if not isinstance(self.fragment_id, str) or not self.fragment_id or not isinstance(self.shortcut, Shortcut):
            raise ShortcutValidationError("Se requiere un fragmento y un atajo válidos.")
