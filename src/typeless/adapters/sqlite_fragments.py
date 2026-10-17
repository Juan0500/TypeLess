"""Repositorio SQLite que recibe únicamente contenido ya protegido."""

from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3

from typeless.application.ports import DataProtectorPort
from typeless.domain.fragments import (
    FragmentNotFoundError,
    FragmentSummary,
    StorageError,
    StoredFragment,
)
from typeless.domain.session import CaptureMode


class SqliteFragmentRepository:
    def __init__(self, path: Path, protector: DataProtectorPort) -> None:
        self._path = path
        self._protector = protector

    @contextmanager
    def _connection(self):
        connection = None
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            connection = sqlite3.connect(self._path, timeout=5)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA secure_delete = ON")
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, 1):
                raise StorageError()
            with connection:
                connection.execute(
                    "CREATE TABLE IF NOT EXISTS fragments ("
                    "identifier TEXT PRIMARY KEY, payload BLOB NOT NULL, "
                    "mode TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"
                )
                connection.execute("PRAGMA user_version = 1")
                yield connection
        except (sqlite3.Error, OSError):
            raise StorageError() from None
        finally:
            if connection is not None:
                connection.close()

    def list_all(self) -> tuple[StoredFragment, ...]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM fragments ORDER BY updated_at DESC, identifier"
            ).fetchall()
        return tuple(self._decode(row) for row in rows)

    def get(self, identifier: str) -> StoredFragment:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM fragments WHERE identifier = ?", (identifier,)
            ).fetchone()
        if row is None:
            raise FragmentNotFoundError()
        return self._decode(row)

    def save(self, fragment: StoredFragment) -> None:
        summary = fragment.summary
        try:
            payload = self._protector.protect(
                json.dumps(
                    {
                        "version": 1,
                        "identifier": summary.identifier,
                        "title": summary.title,
                        "text": fragment.text,
                        "mode": summary.mode.name,
                    },
                    ensure_ascii=False,
                ).encode("utf-8")
            )
        except Exception:
            raise StorageError() from None
        with self._connection() as connection:
            connection.execute(
                "INSERT INTO fragments VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT(identifier) DO UPDATE SET "
                "payload = excluded.payload, mode = excluded.mode, "
                "updated_at = excluded.updated_at",
                (summary.identifier, payload, summary.mode.name, summary.created_at, summary.updated_at),
            )

    def delete(self, identifier: str) -> None:
        with self._connection() as connection:
            deleted = connection.execute(
                "DELETE FROM fragments WHERE identifier = ?", (identifier,)
            ).rowcount
            if not deleted:
                raise FragmentNotFoundError()

    def _decode(self, row: sqlite3.Row) -> StoredFragment:
        try:
            payload = json.loads(self._protector.unprotect(bytes(row["payload"])).decode("utf-8"))
            if (
                payload["version"] != 1
                or payload["identifier"] != row["identifier"]
                or payload["mode"] != row["mode"]
                or not isinstance(payload["title"], str)
                or not isinstance(payload["text"], str)
            ):
                raise ValueError()
            return StoredFragment(
                FragmentSummary(
                    row["identifier"], payload["title"], CaptureMode[row["mode"]],
                    row["created_at"], row["updated_at"],
                ),
                payload["text"],
            )
        except Exception:
            raise StorageError() from None
