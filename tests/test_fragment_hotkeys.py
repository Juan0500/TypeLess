from threading import Event
import unittest

from tests.test_windows_hotkey import FakeHotkeyApi
from typeless.adapters.windows_hotkey import WindowsGlobalHotkey
from typeless.domain.shortcuts import (
    DuplicateShortcutError, HotkeyRegistrationError, Shortcut, ShortcutBinding,
)


class FragmentHotkeyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.api = FakeHotkeyApi()
        self.hotkey = WindowsGlobalHotkey(self.api, release_delay=0)
        self.addCleanup(self.hotkey.stop)
        self.bindings = (ShortcutBinding("uno", Shortcut("K")), ShortcutBinding("dos", Shortcut("F6")))

    def test_dispatches_correct_binding_and_preserves_legacy_f8(self) -> None:
        received, legacy = Event(), Event()
        activations = []
        def activate(binding):
            activations.append(binding)
            received.set()
        self.hotkey.configure(self.bindings, activate)
        self.hotkey.start(legacy.set, lambda: None)
        self.assertEqual((0x4006, ord("K")), self.api.registrations[0x545A])
        self.assertEqual((0x4006, 0x75), self.api.registrations[0x545B])
        self.api.messages.put((1, 0x0312, 0x545B))
        self.assertTrue(received.wait(timeout=1))
        self.assertEqual([self.bindings[1]], activations)
        self.api.emit_hotkey()
        self.assertTrue(legacy.wait(timeout=1))

    def test_alt_variant_uses_native_alt_modifier_and_waits_for_its_release(self) -> None:
        received = Event()
        checked_keys = []
        binding = ShortcutBinding("uno", Shortcut("1", alt=True))
        self.api.is_key_pressed = lambda key: checked_keys.append(key) or False
        self.hotkey.configure((binding,), lambda value: received.set() if value == binding else None)
        self.hotkey.start(lambda: None, lambda: None)
        self.assertEqual((0x4007, ord("1")), self.api.registrations[0x545A])
        self.api.messages.put((1, 0x0312, 0x545A))
        self.assertTrue(received.wait(timeout=1))
        self.assertIn(0x12, checked_keys)

    def test_partial_conflict_releases_every_successful_registration(self) -> None:
        self.api.blocked_keys.add(0x75)
        self.hotkey.configure(self.bindings, lambda binding: None)
        with self.assertRaises(HotkeyRegistrationError) as failure:
            self.hotkey.start(lambda: None, lambda: None)
        self.assertEqual("Ctrl+Shift+F6", failure.exception.combination)
        self.assertEqual({}, self.api.registrations)
        self.assertEqual({0x5459, 0x545A}, set(self.api.unregistered_ids))
        self.assertIsNone(self.hotkey._thread)

    def test_partial_registration_exception_also_releases_resources(self) -> None:
        original = self.api.register_hotkey
        def register(identifier, modifiers, key):
            if key == 0x75:
                raise OSError("fallo sintético")
            return original(identifier, modifiers, key)
        self.api.register_hotkey = register
        self.hotkey.configure(self.bindings, lambda binding: None)
        with self.assertRaises(RuntimeError):
            self.hotkey.start(lambda: None, lambda: None)
        self.assertEqual({}, self.api.registrations)

    def test_conflict_can_be_retried_after_release(self) -> None:
        self.api.blocked_keys.add(ord("K"))
        self.hotkey.configure(self.bindings, lambda binding: None)
        with self.assertRaises(HotkeyRegistrationError):
            self.hotkey.start(lambda: None, lambda: None)
        self.api.blocked_keys.clear()
        self.hotkey.configure(self.bindings, lambda binding: None)
        self.hotkey.start(lambda: None, lambda: None)
        self.assertEqual(3, len(self.api.registrations))
        self.hotkey.stop()
        self.assertEqual({}, self.api.registrations)

    def test_duplicates_are_rejected_before_reserving_anything(self) -> None:
        with self.assertRaises(DuplicateShortcutError):
            self.hotkey.configure((self.bindings[0], ShortcutBinding("otro", Shortcut("K"))), lambda binding: None)
        self.assertEqual({}, self.api.registrations)

    def test_cannot_reconfigure_running_worker(self) -> None:
        self.hotkey.start(lambda: None, lambda: None)
        with self.assertRaises(RuntimeError):
            self.hotkey.configure(self.bindings, lambda binding: None)
        self.assertEqual(1, len(self.api.registrations))

    def test_waits_for_modifier_release_and_stop_cancels_pending_activation(self) -> None:
        checked, activated = Event(), Event()
        def pressed(key):
            if key == 0x11:
                checked.set()
                return True
            return False
        self.api.is_key_pressed = pressed
        self.hotkey.configure(self.bindings, lambda binding: activated.set())
        self.hotkey.start(lambda: None, lambda: None)
        self.api.messages.put((1, 0x0312, 0x545A))
        self.assertTrue(checked.wait(timeout=1))
        self.assertFalse(activated.is_set())
        self.hotkey.stop()
        self.assertFalse(activated.is_set())
        self.assertEqual({}, self.api.registrations)

    def test_unexpected_quit_reports_failure_and_releases_bindings(self) -> None:
        failed = Event()
        self.hotkey.configure(self.bindings, lambda binding: None)
        self.hotkey.start(lambda: None, failed.set)
        self.api.messages.put((0, 0, 0))
        self.assertTrue(failed.wait(timeout=1))
        self.hotkey.stop()
        self.assertEqual({}, self.api.registrations)

    def test_legacy_f8_and_modified_f8_have_distinct_registrations_and_targets(self) -> None:
        legacy, individual = Event(), Event()
        binding = ShortcutBinding("uno", Shortcut("F8"))
        self.hotkey.configure((binding,), lambda received: individual.set() if received == binding else None)
        self.hotkey.start(legacy.set, lambda: None)
        self.assertEqual((0x4000, 0x77), self.api.registrations[0x5459])
        self.assertEqual((0x4006, 0x77), self.api.registrations[0x545A])
        self.api.messages.put((1, 0x0312, 0x545A))
        self.assertTrue(individual.wait(timeout=1))
        self.assertFalse(legacy.is_set())
        self.api.emit_hotkey()
        self.assertTrue(legacy.wait(timeout=1))


if __name__ == "__main__":
    unittest.main()
