"""Datos y errores de la biblioteca de fragmentos."""

from dataclasses import dataclass, field

from typeless.domain.session import CaptureMode
from typeless.domain.shortcuts import Shortcut


class FragmentValidationError(ValueError):
    pass


class FragmentNotFoundError(LookupError):
    def __init__(self) -> None:
        super().__init__("El fragmento ya no está disponible.")


class StorageError(RuntimeError):
    def __init__(self) -> None:
        super().__init__("No fue posible acceder al almacenamiento protegido.")


class SensitiveContentError(ValueError):
    def __init__(self, categories: tuple[str, ...]) -> None:
        self.categories = categories
        super().__init__("Contenido bloqueado por el filtro preventivo.")


@dataclass(frozen=True, slots=True)
class FragmentSummary:
    identifier: str
    title: str = field(repr=False)
    mode: CaptureMode
    created_at: str
    updated_at: str
    shortcut: Shortcut | None = None


@dataclass(frozen=True, slots=True)
class StoredFragment:
    summary: FragmentSummary
    text: str = field(repr=False)
