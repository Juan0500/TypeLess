import unittest
from pathlib import Path
from queue import SimpleQueue
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from pynput import keyboard

from typeless.adapters.pynput_keyboard import (
    PynputGlobalHotkey,
    PynputKeyboardCapture,
    PynputTextInjector,
    key_to_event,
)
from typeless.domain import InputKind


class FakeController:
    def __init__(self) -> None:
        self.actions: list[tuple[str, object]] = []

    def type(self, text: str) -> None:
        self.actions.append(("type", text))

    def press(self, key) -> None:
        self.actions.append(("press", key))

    def release(self, key) -> None:
        self.actions.append(("release", key))


class PynputAdapterTests(unittest.TestCase):
    def test_printable_key_is_normalized(self) -> None:
        event = key_to_event(keyboard.KeyCode.from_char("a"), set())

        self.assertIsNotNone(event)
        self.assertEqual(InputKind.CHARACTER, event.kind)
        self.assertEqual("a", event.value)

    def test_control_combination_is_ignored(self) -> None:
        event = key_to_event(
            keyboard.KeyCode.from_char("v"), {keyboard.Key.ctrl_l}
        )

        self.assertIsNone(event)

    def test_injected_key_is_not_added_to_capture_queue(self) -> None:
        capture = PynputKeyboardCapture()
        event_queue = SimpleQueue()
        capture._event_queue = event_queue

        capture._on_press(keyboard.KeyCode.from_char("x"), injected=True)

        self.assertTrue(event_queue.empty())

    def test_supported_special_keys_are_normalized(self) -> None:
        self.assertEqual(" ", key_to_event(keyboard.Key.space, set()).value)
        self.assertEqual(InputKind.NEWLINE, key_to_event(keyboard.Key.enter, set()).kind)
        self.assertEqual(InputKind.TAB, key_to_event(keyboard.Key.tab, set()).kind)
        self.assertEqual(
            InputKind.BACKSPACE, key_to_event(keyboard.Key.backspace, set()).kind
        )
        self.assertEqual(InputKind.DELETE, key_to_event(keyboard.Key.delete, set()).kind)
        self.assertEqual(
            InputKind.CURSOR_LEFT, key_to_event(keyboard.Key.left, set()).kind
        )
        self.assertEqual(
            InputKind.CURSOR_RIGHT, key_to_event(keyboard.Key.right, set()).kind
        )
        self.assertEqual(InputKind.CURSOR_UP, key_to_event(keyboard.Key.up, set()).kind)
        self.assertEqual(
            InputKind.CURSOR_DOWN, key_to_event(keyboard.Key.down, set()).kind
        )
        self.assertEqual(
            InputKind.CURSOR_HOME, key_to_event(keyboard.Key.home, set()).kind
        )
        self.assertEqual(
            InputKind.CURSOR_END, key_to_event(keyboard.Key.end, set()).kind
        )

    def test_injector_preserves_newline_and_tab(self) -> None:
        controller = FakeController()
        injector = PynputTextInjector(controller)

        injector.inject("a\nb\tc")

        self.assertEqual(
            [
                ("type", "a"),
                ("press", keyboard.Key.enter),
                ("release", keyboard.Key.enter),
                ("type", "b"),
                ("press", keyboard.Key.tab),
                ("release", keyboard.Key.tab),
                ("type", "c"),
            ],
            controller.actions,
        )

    def test_hotkey_activates_only_after_all_its_keys_are_released(self) -> None:
        hotkey = PynputGlobalHotkey()
        activation_queue = SimpleQueue()
        hotkey._queue = activation_queue
        listener = keyboard.Listener()
        hotkey._listener = listener

        hotkey._on_press(keyboard.Key.ctrl_l)
        hotkey._on_press(keyboard.Key.alt_l)
        hotkey._on_press(keyboard.KeyCode.from_char("T"))
        hotkey._on_release(keyboard.KeyCode.from_char("T"))
        hotkey._on_release(keyboard.Key.ctrl_l)

        self.assertTrue(activation_queue.empty())

        hotkey._on_release(keyboard.Key.alt_l)

        self.assertTrue(activation_queue.get_nowait())
        hotkey._listener = None
        listener.stop()


if __name__ == "__main__":
    unittest.main()
