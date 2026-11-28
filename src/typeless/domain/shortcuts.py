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
    """Ctrl+Shift, Alt opcional y una tecla estable, en formato canónico."""

    key: str
    alt: bool = False

    def __post_init__(self) -> None:
        if (
            not isinstance(self.key, str) or self.key not in _KEYS
            or not isinstance(self.alt, bool)
        ):
            raise ShortcutValidationError(
                "Usa Ctrl+Shift (Alt es opcional) y una letra, un número o F1 a F11."
            )

    @classmethod
    def parse(cls, value: str) -> "Shortcut":
        if not isinstance(value, str):
            raise ShortcutValidationError("Se requiere una combinación de teclas.")
        parts = [_ALIASES.get(part.strip().upper(), part.strip().upper()) for part in value.split("+")]
        modifiers = {"CTRL", "ALT", "SHIFT"}
        keys = [part for part in parts if part not in modifiers]
        valid_length = len(parts) in {3, 4}
        if (
            not valid_length or len(set(parts)) != len(parts) or "CTRL" not in parts
            or "SHIFT" not in parts or len(keys) != 1
            or (len(parts) == 4 and "ALT" not in parts)
        ):
            raise ShortcutValidationError(
                "Usa Ctrl+Shift (Alt es opcional) y una letra, un número o F1 a F11. "
                "F8 sin modificadores está reservado."
            )
        return cls(keys[0], alt="ALT" in parts)

    def __str__(self) -> str:
        modifiers = "Ctrl+Alt+Shift" if self.alt else "Ctrl+Shift"
        return f"{modifiers}+{self.key}"


@dataclass(frozen=True, slots=True)
class ShortcutBinding:
    fragment_id: str
    shortcut: Shortcut

    def __post_init__(self) -> None:
        if not isinstance(self.fragment_id, str) or not self.fragment_id or not isinstance(self.shortcut, Shortcut):
            raise ShortcutValidationError("Se requiere un fragmento y un atajo válidos.")
