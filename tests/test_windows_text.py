import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.adapters.windows_text import (
    WindowsInputSender,
    WindowsNotepadTextInserter,
    WindowsTextInjector,
)


class FakeWindowsInputSender:
    def __init__(self) -> None:
        self.actions: list[tuple[str, object]] = []

    def send_unicode(self, text: str) -> None:
        self.actions.append(("unicode", text))

    def send_virtual_key(self, virtual_key: int) -> None:
        self.actions.append(("virtual_key", virtual_key))


class FakeDirectInserter:
    def __init__(self, result: bool) -> None:
        self.result = result
        self.texts: list[str] = []

    def try_insert(self, text: str) -> bool:
        self.texts.append(text)
        return self.result


class FakeNotepadApi:
    def __init__(
        self,
        window_class: str = "Notepad",
        editor: int | None = 200,
    ) -> None:
        self.window_class = window_class
        self.editor = editor
        self.replacements: list[tuple[int, str]] = []

    def foreground_window(self) -> int:
        return 100

    def class_name(self, window: int) -> str:
        return self.window_class

    def find_visible_child(self, parent: int, class_name: str) -> int | None:
        return self.editor

    def replace_selection(self, editor: int, text: str) -> None:
        self.replacements.append((editor, text))


class WindowsTextInjectorTests(unittest.TestCase):
    def test_utf16_conversion_preserves_supplementary_characters(self) -> None:
        self.assertEqual(
            [0x0041, 0xD83D, 0xDE00],
            WindowsInputSender._utf16_code_units("A😀"),
        )

    def test_unicode_fallback_preserves_symbols_newline_and_tab(self) -> None:
        sender = FakeWindowsInputSender()
        injector = WindowsTextInjector(sender, inter_chunk_delay=0)

        injector.inject("<h1>¡Hola!</h1>\n\tFin")

        self.assertEqual(
            [
                *(("unicode", character) for character in "<h1>¡Hola!</h1>"),
                ("virtual_key", 0x0D),
                ("virtual_key", 0x09),
                ("unicode", "F"),
                ("unicode", "i"),
                ("unicode", "n"),
            ],
            sender.actions,
        )

    def test_direct_insertion_bypasses_keyboard_events(self) -> None:
        sender = FakeWindowsInputSender()
        direct_inserter = FakeDirectInserter(True)
        injector = WindowsTextInjector(
            sender,
            direct_inserter=direct_inserter,
            inter_chunk_delay=0,
        )

        injector.inject("<html>\n</html>")

        self.assertEqual(["<html>\n</html>"], direct_inserter.texts)
        self.assertEqual([], sender.actions)

    def test_notepad_inserter_ignores_other_foreground_windows(self) -> None:
        api = FakeNotepadApi(window_class="Chrome_WidgetWin_1")
        inserter = WindowsNotepadTextInserter(api)

        inserted = inserter.try_insert("texto")

        self.assertFalse(inserted)
        self.assertEqual([], api.replacements)

    def test_notepad_inserter_reports_missing_visible_editor(self) -> None:
        api = FakeNotepadApi(editor=None)
        inserter = WindowsNotepadTextInserter(api)

        with self.assertRaisesRegex(OSError, "editor activo"):
            inserter.try_insert("texto")
        self.assertEqual([], api.replacements)

    def test_notepad_inserter_normalizes_line_endings(self) -> None:
        api = FakeNotepadApi()
        inserter = WindowsNotepadTextInserter(api)

        inserted = inserter.try_insert("a\nb\r\nc\rd")

        self.assertTrue(inserted)
        self.assertEqual([(200, "a\r\nb\r\nc\r\nd")], api.replacements)


if __name__ == "__main__":
    unittest.main()
