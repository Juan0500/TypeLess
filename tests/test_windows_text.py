import unittest
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.adapters.windows_text import (
    CharacterMapping,
    WindowsInputSender,
    WindowsTextInjector,
)


class FakeWindowsInputSender:
    def __init__(self) -> None:
        self.actions: list[tuple[str, object]] = []

    def send_character(self, character: str) -> None:
        self.actions.append(("character", character))

    def send_virtual_key(self, virtual_key: int) -> None:
        self.actions.append(("virtual_key", virtual_key))


class FakeKeyboardInputApi:
    def __init__(
        self,
        mapping: CharacterMapping | None,
        *,
        caps_lock: bool = False,
    ) -> None:
        self.mapping = mapping
        self.caps_lock = caps_lock
        self.batches = []

    def map_character(self, character: str) -> CharacterMapping | None:
        return self.mapping

    def caps_lock_active(self) -> bool:
        return self.caps_lock

    def send(self, inputs) -> None:
        self.batches.append(inputs)


def input_summary(inputs) -> list[tuple[int, int, int]]:
    return [
        (
            item.value.keyboard.virtual_key,
            item.value.keyboard.scan_code,
            item.value.keyboard.flags,
        )
        for item in inputs
    ]


class WindowsTextInjectorTests(unittest.TestCase):
    def test_utf16_conversion_preserves_supplementary_characters(self) -> None:
        self.assertEqual(
            [0x0041, 0xD83D, 0xDE00],
            WindowsInputSender._utf16_code_units("A😀"),
        )

    def test_injector_preserves_symbols_newline_and_tab(self) -> None:
        sender = FakeWindowsInputSender()
        injector = WindowsTextInjector(sender, inter_chunk_delay=0)

        injector.inject("<h1>¡Hola!</h1>\n\tFin")

        self.assertEqual(
            [
                *(("character", character) for character in "<h1>¡Hola!</h1>"),
                ("virtual_key", 0x0D),
                ("virtual_key", 0x09),
                ("character", "F"),
                ("character", "i"),
                ("character", "n"),
            ],
            sender.actions,
        )

    def test_sender_uses_virtual_keys_with_required_modifiers(self) -> None:
        api = FakeKeyboardInputApi(CharacterMapping(virtual_key=0xE2, shift_state=1))
        sender = WindowsInputSender(api)

        sender.send_character(">")

        self.assertEqual(
            [
                (0x10, 0, 0),
                (0xE2, 0, 0),
                (0xE2, 0, 0x0002),
                (0x10, 0, 0x0002),
            ],
            input_summary(api.batches[0]),
        )

    def test_sender_falls_back_to_unicode_for_unmapped_character(self) -> None:
        api = FakeKeyboardInputApi(None)
        sender = WindowsInputSender(api)

        sender.send_character("λ")

        self.assertEqual(
            [
                (0, ord("λ"), 0x0004),
                (0, ord("λ"), 0x0006),
            ],
            input_summary(api.batches[0]),
        )

    def test_sender_uses_unicode_for_supplementary_character(self) -> None:
        api = FakeKeyboardInputApi(CharacterMapping(virtual_key=0, shift_state=0))
        sender = WindowsInputSender(api)

        sender.send_character("😀")

        self.assertEqual(
            [
                (0, 0xD83D, 0x0004),
                (0, 0xD83D, 0x0006),
                (0, 0xDE00, 0x0004),
                (0, 0xDE00, 0x0006),
            ],
            input_summary(api.batches[0]),
        )

    def test_caps_lock_inverts_shift_for_ascii_letters(self) -> None:
        api = FakeKeyboardInputApi(
            CharacterMapping(virtual_key=0x41, shift_state=0),
            caps_lock=True,
        )
        sender = WindowsInputSender(api)

        sender.send_character("a")

        self.assertEqual(
            [
                (0x10, 0, 0),
                (0x41, 0, 0),
                (0x41, 0, 0x0002),
                (0x10, 0, 0x0002),
            ],
            input_summary(api.batches[0]),
        )


if __name__ == "__main__":
    unittest.main()
