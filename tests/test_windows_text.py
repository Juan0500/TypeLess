import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.adapters.windows_text import WindowsInputSender, WindowsTextInjector


class FakeWindowsInputSender:
    def __init__(self) -> None:
        self.actions: list[tuple[str, object]] = []

    def send_unicode(self, text: str) -> None:
        self.actions.append(("unicode", text))

    def send_virtual_key(self, virtual_key: int) -> None:
        self.actions.append(("virtual_key", virtual_key))


class WindowsTextInjectorTests(unittest.TestCase):
    def test_utf16_conversion_preserves_supplementary_characters(self) -> None:
        self.assertEqual(
            [0x0041, 0xD83D, 0xDE00],
            WindowsInputSender._utf16_code_units("A😀"),
        )

    def test_injector_preserves_symbols_newline_and_tab(self) -> None:
        sender = FakeWindowsInputSender()
        injector = WindowsTextInjector(
            sender, chunk_size=64, inter_chunk_delay=0
        )

        injector.inject("<h1>¡Hola!</h1>\n\tFin")

        self.assertEqual(
            [
                ("unicode", "<h1>¡Hola!</h1>"),
                ("virtual_key", 0x0D),
                ("virtual_key", 0x09),
                ("unicode", "Fin"),
            ],
            sender.actions,
        )

    def test_default_injector_sends_one_character_per_batch(self) -> None:
        sender = FakeWindowsInputSender()
        injector = WindowsTextInjector(sender, inter_chunk_delay=0)

        injector.inject("<A>")

        self.assertEqual(
            [
                ("unicode", "<"),
                ("unicode", "A"),
                ("unicode", ">"),
            ],
            sender.actions,
        )

    def test_long_text_is_sent_in_ordered_chunks(self) -> None:
        sender = FakeWindowsInputSender()
        injector = WindowsTextInjector(
            sender, chunk_size=4, inter_chunk_delay=0
        )

        injector.inject("abcdefghij")

        self.assertEqual(
            [
                ("unicode", "abcd"),
                ("unicode", "efgh"),
                ("unicode", "ij"),
            ],
            sender.actions,
        )


if __name__ == "__main__":
    unittest.main()
