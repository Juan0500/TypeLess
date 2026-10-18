"""Casos de uso de la biblioteca con filtrado antes de cada escritura."""

from dataclasses import replace
from datetime import datetime, timezone
from uuid import uuid4

from typeless.application.ports import FragmentRepositoryPort
from typeless.domain.fragments import (
    FragmentSummary,
    FragmentValidationError,
    SensitiveContentError,
    StoredFragment,
)
from typeless.domain.sensitive_filter import SensitiveContentFilter
from typeless.domain.session import CaptureMode
from typeless.domain.shortcuts import Shortcut


class FragmentLibrary:
    def __init__(
        self,
        repository: FragmentRepositoryPort,
        content_filter: SensitiveContentFilter | None = None,
    ) -> None:
        self._repository = repository
        self._filter = content_filter or SensitiveContentFilter()

    def summaries(self) -> tuple[FragmentSummary, ...]:
        return tuple(fragment.summary for fragment in self._repository.list_all())

    def get(self, identifier: str) -> StoredFragment:
        return self._repository.get(identifier)

    def save(
        self,
        title: str,
        text: str,
        mode: CaptureMode = CaptureMode.SAFE,
        identifier: str | None = None,
    ) -> StoredFragment:
        if not isinstance(mode, CaptureMode):
            raise FragmentValidationError("Se requiere un modo de guardado válido.")
        title = title.strip()
        if not title or len(title) > 120:
            raise FragmentValidationError("El título debe tener entre 1 y 120 caracteres.")
        if not text:
            raise FragmentValidationError("No se puede guardar un fragmento vacío.")
        if mode is CaptureMode.SAFE:
            categories = self._filter.inspect(title + "\n" + text)
            if categories:
                raise SensitiveContentError(categories)

        now = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        created_at = now
        shortcut = None
        if identifier is not None:
            previous = self._repository.get(identifier).summary
            created_at = previous.created_at
            shortcut = previous.shortcut
        fragment = StoredFragment(
            FragmentSummary(identifier or uuid4().hex, title, mode, created_at, now, shortcut),
            text,
        )
        self._repository.save(fragment)
        return fragment

    def delete(self, identifier: str) -> None:
        self._repository.delete(identifier)

    def assign_shortcut(self, identifier: str, combination: str | None) -> FragmentSummary:
        shortcut = Shortcut.parse(combination) if combination is not None else None
        previous = self._repository.get(identifier).summary
        self._repository.assign_shortcut(identifier, shortcut)
        return replace(previous, shortcut=shortcut)
