"""Casos de uso de la biblioteca con filtrado antes de cada escritura."""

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
        if identifier is not None:
            created_at = self._repository.get(identifier).summary.created_at
        fragment = StoredFragment(
            FragmentSummary(identifier or uuid4().hex, title, mode, created_at, now),
            text,
        )
        self._repository.save(fragment)
        return fragment

    def delete(self, identifier: str) -> None:
        self._repository.delete(identifier)
