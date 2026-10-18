import unittest
from pathlib import Path
from queue import Queue
from threading import Event
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from typeless.adapters.windows_hotkey import WindowsGlobalHotkey


class FakeHotkeyApi:
    def __init__(self, registration_succeeds: bool = True) -> None:
        self.registration_succeeds = registration_succeeds
        self.messages: Queue[tuple[int, int, int]] = Queue()
        self.registered = False
        self.unregistered = False
        self.registered_call: tuple[int, int, int] | None = None
        self.registrations: dict[int, tuple[int, int]] = {}
        self.unregistered_ids: list[int] = []
        self.blocked_keys: set[int] = set()

    def register_hotkey(self, identifier: int, modifiers: int, key: int) -> bool:
        self.registered_call = (identifier, modifiers, key)
        self.registered = self.registration_succeeds and key not in self.blocked_keys
        if self.registered:
            self.registrations[identifier] = (modifiers, key)
        return self.registered

    def unregister_hotkey(self, identifier: int) -> None:
        self.unregistered = True
        self.unregistered_ids.append(identifier)
        self.registrations.pop(identifier, None)

    def get_current_thread_id(self) -> int:
        self.messages = Queue()
        return 1

    def get_message(self) -> tuple[int, int, int]:
        return self.messages.get(timeout=1)

    def post_quit(self, thread_id: int) -> None:
        self.messages.put((0, 0, 0))

    def is_key_pressed(self, virtual_key: int) -> bool:
        return False

    def emit_hotkey(self) -> None:
        self.messages.put((1, 0x0312, 0x5459))


class WindowsGlobalHotkeyTests(unittest.TestCase):
    def test_registered_hotkey_dispatches_activation(self) -> None:
        api = FakeHotkeyApi()
        activated = Event()
        failed = Event()
        hotkey = WindowsGlobalHotkey(api=api, release_delay=0)

        hotkey.start(activated.set, failed.set)
        api.emit_hotkey()

        self.assertTrue(activated.wait(timeout=1))
        self.assertFalse(failed.is_set())
        self.assertEqual(api.registered_call, (0x5459, 0x4000, 0x77))
        hotkey.stop()
        self.assertTrue(api.unregistered)

    def test_registration_conflict_is_reported(self) -> None:
        api = FakeHotkeyApi(registration_succeeds=False)
        hotkey = WindowsGlobalHotkey(api=api, release_delay=0)

        with self.assertRaisesRegex(RuntimeError, "ocupado"):
            hotkey.start(lambda: None, lambda: None)


if __name__ == "__main__":
    unittest.main()
