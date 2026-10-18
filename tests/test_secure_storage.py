from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.application.library import FragmentLibrary
from typeless.domain.fragments import FragmentNotFoundError, FragmentValidationError, SensitiveContentError, StorageError
from typeless.domain.session import CaptureMode


class SecureStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "fragments.sqlite3"
        self.protector = WindowsDataProtector()
        self.repository = SqliteFragmentRepository(self.path, self.protector)
        self.library = FragmentLibrary(self.repository)

    def test_round_trip_survives_reopening_without_plaintext_on_disk(self) -> None:
        title = "Título protegido único"
        text = "<html>\n\t¡Hola! ñ 😀\n</html>"
        saved = self.library.save(title, text)
        reopened = FragmentLibrary(SqliteFragmentRepository(self.path, WindowsDataProtector()))

        recovered = reopened.get(saved.summary.identifier)

        self.assertEqual(text, recovered.text)
        self.assertEqual(title, recovered.summary.title)
        for encoding in ("utf-8", "utf-16-le"):
            self.assertNotIn(title.encode(encoding), self.path.read_bytes())
            self.assertNotIn(text.encode(encoding), self.path.read_bytes())

    def test_filter_blocks_entire_fragment_before_any_database_is_created(self) -> None:
        with self.assertRaises(SensitiveContentError) as failure:
            self.library.save("Ejemplo", "password = 'valor_sintetico'")

        self.assertFalse(self.path.exists())
        self.assertEqual(("credencial asignada",), failure.exception.categories)
        self.assertNotIn("valor_sintetico", str(failure.exception))

    def test_total_control_skips_filter_but_still_encrypts(self) -> None:
        text = "password = 'valor_sintetico'"
        saved = self.library.save("Prueba", text, CaptureMode.TOTAL_CONTROL)

        self.assertEqual(text, self.repository.get(saved.summary.identifier).text)
        self.assertNotIn(text.encode(), self.path.read_bytes())

    def test_update_and_delete_are_persistent(self) -> None:
        saved = self.library.save("Uno", "original")
        updated = self.library.save("Dos", "modificado", identifier=saved.summary.identifier)

        self.assertEqual(saved.summary.created_at, updated.summary.created_at)
        self.assertEqual("modificado", self.library.get(saved.summary.identifier).text)
        self.assertEqual(1, len(self.library.summaries()))
        self.library.delete(saved.summary.identifier)
        self.assertEqual((), self.library.summaries())
        with self.assertRaises(FragmentNotFoundError):
            self.library.get(saved.summary.identifier)

    def test_safe_edit_of_total_control_fragment_does_not_inherit_bypass(self) -> None:
        saved = self.library.save("Original", "password='ejemplo'", CaptureMode.TOTAL_CONTROL)

        with self.assertRaises(SensitiveContentError):
            self.library.save("Editado", "password='otro'", identifier=saved.summary.identifier)

        self.assertEqual("password='ejemplo'", self.library.get(saved.summary.identifier).text)

    def test_corrupt_ciphertext_fails_without_exposing_content(self) -> None:
        saved = self.library.save("Privado", "contenido de prueba")
        with closing(sqlite3.connect(self.path)) as connection:
            with connection:
                connection.execute("UPDATE fragments SET payload = ?", (b"corrupto",))

        with self.assertRaises(StorageError) as failure:
            self.library.get(saved.summary.identifier)
        self.assertNotIn("contenido de prueba", str(failure.exception))

    def test_encryption_failure_never_creates_database(self) -> None:
        class FailingProtector:
            def protect(self, data: bytes) -> bytes:
                raise RuntimeError("fallo sintético")

        library = FragmentLibrary(SqliteFragmentRepository(self.path, FailingProtector()))
        with self.assertRaises(StorageError):
            library.save("Prueba", "contenido")
        self.assertFalse(self.path.exists())

    def test_unknown_schema_is_not_overwritten(self) -> None:
        with closing(sqlite3.connect(self.path)) as connection:
            connection.execute("PRAGMA user_version = 99")
        with self.assertRaises(StorageError):
            self.library.summaries()
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(99, connection.execute("PRAGMA user_version").fetchone()[0])

    def test_filter_checks_title_as_well_as_text(self) -> None:
        with self.assertRaises(SensitiveContentError):
            self.library.save("persona@example.test", "texto sin credenciales")
        self.assertFalse(self.path.exists())

    def test_ciphertext_cannot_be_swapped_between_identifiers(self) -> None:
        first = self.library.save("Uno", "primero")
        second = self.library.save("Dos", "segundo")
        with closing(sqlite3.connect(self.path)) as connection:
            with connection:
                payload = connection.execute(
                    "SELECT payload FROM fragments WHERE identifier = ?", (first.summary.identifier,)
                ).fetchone()[0]
                connection.execute(
                    "UPDATE fragments SET payload = ? WHERE identifier = ?", (payload, second.summary.identifier)
                )
        with self.assertRaises(StorageError):
            self.library.get(second.summary.identifier)

    def test_one_hundred_create_read_update_delete_cycles(self) -> None:
        for cycle in range(100):
            saved = self.library.save(f"Fragmento {cycle}", "<h1>Hola</h1>\n")
            self.assertEqual("<h1>Hola</h1>\n", self.library.get(saved.summary.identifier).text)
            self.library.save("Editado", "texto modificado", identifier=saved.summary.identifier)
            self.assertEqual("texto modificado", self.library.get(saved.summary.identifier).text)
            self.library.delete(saved.summary.identifier)
        self.assertEqual((), self.library.summaries())

    def test_fragment_can_be_decrypted_by_a_new_python_process(self) -> None:
        saved = self.library.save("Reinicio", "texto persistente de prueba")
        child_code = (
            "import sys; from pathlib import Path; "
            "from typeless.adapters.sqlite_fragments import SqliteFragmentRepository; "
            "from typeless.adapters.windows_dpapi import WindowsDataProtector; "
            "repository = SqliteFragmentRepository(Path(sys.argv[1]), WindowsDataProtector()); "
            "assert repository.get(sys.argv[2]).text == 'texto persistente de prueba'"
        )
        result = subprocess.run(
            [sys.executable, "-c", child_code, str(self.path), saved.summary.identifier],
            capture_output=True, timeout=15,
        )
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(b"", result.stderr)

    def test_rejected_sqlite_update_preserves_previous_fragment(self) -> None:
        saved = self.library.save("Original", "contenido original")
        with closing(sqlite3.connect(self.path)) as connection:
            with connection:
                connection.execute(
                    "CREATE TRIGGER reject_update BEFORE UPDATE ON fragments "
                    "BEGIN SELECT RAISE(ABORT, 'escritura rechazada'); END"
                )
        with self.assertRaises(StorageError):
            self.library.save("Cambio", "otro contenido", identifier=saved.summary.identifier)
        restored = self.library.get(saved.summary.identifier)
        self.assertEqual("contenido original", restored.text)
        self.assertEqual("Original", restored.summary.title)

    def test_invalid_mode_cannot_bypass_filter(self) -> None:
        with self.assertRaises(FragmentValidationError):
            self.library.save("Prueba", "password='ejemplo'", mode=None)
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
