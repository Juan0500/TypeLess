from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.application.library import FragmentLibrary
from typeless.domain.fragments import FragmentNotFoundError, StorageError
from typeless.domain import CaptureMode
from typeless.domain.shortcuts import DuplicateShortcutError, Shortcut, ShortcutValidationError


class ShortcutTests(unittest.TestCase):
    def test_normalizes_order_case_spaces_and_modifier_aliases(self) -> None:
        for value in (" ctrl + shift + k ", "K+Shift+Control", "Mayús+Control+k"):
            with self.subTest(value=value):
                self.assertEqual("Ctrl+Shift+K", str(Shortcut.parse(value)))
        self.assertEqual("Ctrl+Alt+Shift+1", str(Shortcut.parse("1+mayús+alt+control")))

    def test_accepts_supported_letters_digits_and_function_keys(self) -> None:
        for key in ("A", "Z", "0", "9", "F1", "F8", "F11"):
            self.assertEqual(key, Shortcut.parse(f"Ctrl+Shift+{key}").key)
            self.assertEqual(Shortcut(key, alt=True), Shortcut.parse(f"Ctrl+Alt+Shift+{key}"))

    def test_rejects_reserved_unsupported_and_ambiguous_combinations(self) -> None:
        for value in ("", "F8", "F12", "Ctrl+Shift+F12", "Alt+F4", "Win+L", "Ctrl+Alt+Delete",
                      "Ctrl+Alt+T", "Ctrl+Shift+Esc", "Ctrl+Shift+Tab", "Ctrl+Shift+ñ",
                      "Ctrl+AltGr+Shift+K",
                      "Ctrl+Ctrl+Shift+K", "Ctrl+Shift+K+L", "Ctrl+Shift+", "Ctrl+Shift+F01", None):
            with self.subTest(value=value), self.assertRaises(ShortcutValidationError):
                Shortcut.parse(value)

    def test_constructor_cannot_bypass_key_validation(self) -> None:
        with self.assertRaises(ShortcutValidationError):
            Shortcut("F12")


class ShortcutStorageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "fragments.sqlite3"
        self.protector = WindowsDataProtector()
        self.repository = SqliteFragmentRepository(self.path, self.protector)
        self.library = FragmentLibrary(self.repository)

    def legacy_database(self) -> bytes:
        payload = self.protector.protect(json.dumps({
            "version": 1, "identifier": "legacy", "title": "Ejemplo anterior",
            "text": "<h1>Árbol</h1>\n\tfin", "mode": "SAFE",
        }, ensure_ascii=False).encode("utf-8"))
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(
                "CREATE TABLE fragments (identifier TEXT PRIMARY KEY, payload BLOB NOT NULL, "
                "mode TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"
            )
            connection.execute("INSERT INTO fragments VALUES (?, ?, ?, ?, ?)",
                               ("legacy", payload, "SAFE", "2026-10-17", "2026-10-17"))
            connection.execute("PRAGMA user_version = 1")
        return payload

    def test_migrates_v1_preserving_ciphertext_dates_text_and_mode(self) -> None:
        original_payload = self.legacy_database()
        restored = self.library.get("legacy")
        self.assertEqual("<h1>Árbol</h1>\n\tfin", restored.text)
        self.assertEqual("2026-10-17", restored.summary.created_at)
        self.assertEqual("2026-10-17", restored.summary.updated_at)
        self.assertEqual("Ejemplo anterior", restored.summary.title)
        self.assertEqual(CaptureMode.SAFE, restored.summary.mode)
        self.assertIsNone(restored.summary.shortcut)
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(2, connection.execute("PRAGMA user_version").fetchone()[0])
            self.assertEqual(original_payload, connection.execute("SELECT payload FROM fragments").fetchone()[0])
        self.library.assign_shortcut("legacy", "Shift+Ctrl+F6")
        self.assertEqual("Ctrl+Shift+F6", str(self.library.get("legacy").summary.shortcut))

    def test_failed_migration_preserves_schema_version_and_old_rows(self) -> None:
        original_payload = self.legacy_database()
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("CREATE VIEW fragment_shortcuts AS SELECT identifier FROM fragments")
        with self.assertRaises(StorageError):
            self.library.summaries()
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(1, connection.execute("PRAGMA user_version").fetchone()[0])
            self.assertEqual(original_payload, connection.execute("SELECT payload FROM fragments").fetchone()[0])

    def test_assignment_survives_repository_and_process_restart(self) -> None:
        saved = self.library.save("Ejemplo", "contenido sintético")
        self.library.assign_shortcut(saved.summary.identifier, "ctrl+alt+shift+k")
        reopened = FragmentLibrary(SqliteFragmentRepository(self.path, WindowsDataProtector()))
        self.assertEqual(Shortcut("K", alt=True), reopened.get(saved.summary.identifier).summary.shortcut)
        child_code = (
            "import sys; from pathlib import Path; "
            "from typeless.adapters.sqlite_fragments import SqliteFragmentRepository; "
            "from typeless.adapters.windows_dpapi import WindowsDataProtector; "
            "r = SqliteFragmentRepository(Path(sys.argv[1]), WindowsDataProtector()); "
            "assert str(r.get(sys.argv[2]).summary.shortcut) == 'Ctrl+Alt+Shift+K'"
        )
        result = subprocess.run([sys.executable, "-c", child_code, str(self.path), saved.summary.identifier],
                                capture_output=True, timeout=15)
        self.assertEqual(0, result.returncode)
        self.assertEqual(b"", result.stdout + result.stderr)

    def test_duplicate_after_normalization_is_rejected_without_changes(self) -> None:
        first = self.library.save("Uno", "primero")
        second = self.library.save("Dos", "segundo")
        self.library.assign_shortcut(first.summary.identifier, "Ctrl+Shift+K")
        with self.assertRaises(DuplicateShortcutError):
            self.library.assign_shortcut(second.summary.identifier, "k+shift+control")
        self.assertIsNone(self.library.get(second.summary.identifier).summary.shortcut)
        self.assertEqual(Shortcut("K"), self.library.get(first.summary.identifier).summary.shortcut)

    def test_can_edit_and_remove_association_without_changing_fragment(self) -> None:
        saved = self.library.save("Original", "texto\n\t<>")
        identifier = saved.summary.identifier
        self.library.assign_shortcut(identifier, "Ctrl+Shift+K")
        self.library.assign_shortcut(identifier, "Ctrl+Alt+Shift+F6")
        self.assertEqual(Shortcut("F6", alt=True), self.library.get(identifier).summary.shortcut)
        self.library.assign_shortcut(identifier, None)
        restored = self.library.get(identifier)
        self.assertIsNone(restored.summary.shortcut)
        self.assertEqual(saved.text, restored.text)
        self.assertEqual(saved.summary.updated_at, restored.summary.updated_at)

    def test_content_edit_preserves_shortcut(self) -> None:
        saved = self.library.save("Uno", "original")
        self.library.assign_shortcut(saved.summary.identifier, "Ctrl+Shift+K")
        edited = self.library.save("Editado", "modificado", identifier=saved.summary.identifier)
        self.assertEqual(Shortcut("K"), edited.summary.shortcut)
        self.assertEqual(edited, self.library.get(saved.summary.identifier))

    def test_fragment_deletion_cascades_and_frees_combination(self) -> None:
        saved = self.library.save("Uno", "original")
        self.library.assign_shortcut(saved.summary.identifier, "Ctrl+Shift+K")
        self.library.delete(saved.summary.identifier)
        other = self.library.save("Dos", "segundo")
        self.library.assign_shortcut(other.summary.identifier, "Ctrl+Shift+K")
        self.assertEqual(Shortcut("K"), self.library.get(other.summary.identifier).summary.shortcut)

    def test_unknown_fragment_cannot_leave_orphan_association(self) -> None:
        with self.assertRaises(FragmentNotFoundError):
            self.library.assign_shortcut("inexistente", "Ctrl+Shift+K")
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(0, connection.execute("SELECT count(*) FROM fragment_shortcuts").fetchone()[0])

    def test_failed_update_preserves_previous_association(self) -> None:
        saved = self.library.save("Uno", "original")
        self.library.assign_shortcut(saved.summary.identifier, "Ctrl+Shift+K")
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("CREATE TRIGGER reject_shortcut BEFORE UPDATE ON fragment_shortcuts "
                               "BEGIN SELECT RAISE(ABORT, 'rechazo sintético'); END")
        with self.assertRaises(StorageError):
            self.library.assign_shortcut(saved.summary.identifier, "Ctrl+Shift+L")
        self.assertEqual(Shortcut("K"), self.library.get(saved.summary.identifier).summary.shortcut)

    def test_damaged_v2_schema_is_not_silently_recreated_as_empty_library(self) -> None:
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("PRAGMA user_version = 2")
            connection.execute("CREATE TABLE fragment_shortcuts (fragment_id TEXT PRIMARY KEY, shortcut TEXT)")
        with self.assertRaises(StorageError):
            self.library.summaries()
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertIsNone(connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'fragments'"
            ).fetchone())
            self.assertEqual(2, connection.execute("PRAGMA user_version").fetchone()[0])


if __name__ == "__main__":
    unittest.main()
