from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Event, Thread
import unittest

from tests.test_application import FakeCapture, FakeInjector
from tests.test_windows_hotkey import FakeHotkeyApi
from typeless.adapters.sqlite_fragments import SqliteFragmentRepository
from typeless.adapters.windows_dpapi import WindowsDataProtector
from typeless.adapters.windows_hotkey import WindowsGlobalHotkey
from typeless.application import TypeLessApplication
from typeless.application.library import FragmentLibrary
from typeless.domain import CaptureSession, InvalidTransitionError, SessionState
from typeless.domain.shortcuts import DuplicateShortcutError, Shortcut


class ShortcutApplicationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "fragments.sqlite3"
        self.library = FragmentLibrary(SqliteFragmentRepository(self.path, WindowsDataProtector()))
        self.first = self.library.save("Uno", "<h1>Primero</h1>\n\tfin")
        self.second = self.library.save("Dos", "<h2>Segundo</h2>")
        self.api = FakeHotkeyApi()
        self.hotkey = WindowsGlobalHotkey(self.api, release_delay=0)
        self.injector = FakeInjector()
        self.application = TypeLessApplication(CaptureSession(), FakeCapture(), self.injector, self.hotkey, self.library)
        self.addCleanup(self.application.shutdown)
        self.application.start_services()

    def assign(self, key="K", fragment=None) -> bool:
        return self.application.assign_shortcut((fragment or self.first).summary.identifier, f"Ctrl+Shift+{key}")

    def test_bound_shortcut_ignores_current_selection_and_f8_keeps_it(self) -> None:
        self.assertTrue(self.assign())
        self.application.select_fragment(self.second.summary.identifier)
        completed, legacy_completed = Event(), Event()
        def inject(text):
            self.injector.injected.append(text)
            completed.set()
            if len(self.injector.injected) == 2:
                legacy_completed.set()
        self.injector.inject = inject
        self.api.messages.put((1, 0x0312, 0x545A))
        self.assertTrue(completed.wait(timeout=1))
        self.assertEqual(self.first.text, self.injector.injected[0])
        self.assertEqual(self.second.summary.identifier, self.application.snapshot.selected_fragment_id)
        self.api.emit_hotkey()
        self.assertTrue(legacy_completed.wait(timeout=1))
        self.assertEqual([self.first.text, self.second.text], self.injector.injected)

    def test_duplicate_is_rejected_before_stopping_registry(self) -> None:
        self.assertTrue(self.assign())
        unregistered = len(self.api.unregistered_ids)
        with self.assertRaises(DuplicateShortcutError):
            self.assign(fragment=self.second)
        self.assertEqual(unregistered, len(self.api.unregistered_ids))
        self.assertIsNone(self.library.get(self.second.summary.identifier).summary.shortcut)

    def test_external_conflict_restores_old_registry_and_does_not_persist(self) -> None:
        self.assertTrue(self.assign())
        self.api.blocked_keys.add(ord("L"))
        self.assertFalse(self.assign("L"))
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertEqual({0x77, ord("K")}, {key for _, key in self.api.registrations.values()})
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertIn("restauraron", self.application.snapshot.notice_message)

    def test_sqlite_failure_restores_previous_native_registration(self) -> None:
        self.assertTrue(self.assign())
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("CREATE TRIGGER reject_shortcut BEFORE UPDATE ON fragment_shortcuts "
                               "BEGIN SELECT RAISE(ABORT, 'rechazo sintético'); END")
        self.assertFalse(self.assign("L"))
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertEqual({0x77, ord("K")}, {key for _, key in self.api.registrations.values()})
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)

    def test_failed_restore_stays_in_error_and_preserves_persisted_association(self) -> None:
        self.assertTrue(self.assign())
        self.api.blocked_keys.update({ord("K"), ord("L")})
        self.assertFalse(self.assign("L"))
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertEqual({}, self.api.registrations)
        self.api.blocked_keys.clear()
        self.application.reset_error()
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertEqual(2, len(self.api.registrations))

    def test_edit_remove_and_deleted_fragment_release_native_associations(self) -> None:
        self.assign()
        self.assign("L")
        self.assertEqual({0x77, ord("L")}, {key for _, key in self.api.registrations.values()})
        self.assertTrue(self.application.assign_shortcut(self.first.summary.identifier, None))
        self.assertEqual({0x77}, {key for _, key in self.api.registrations.values()})
        self.assign()
        self.application.delete_fragment(self.first.summary.identifier)
        self.assertEqual({0x77}, {key for _, key in self.api.registrations.values()})
        self.assertFalse(any(item.identifier == self.first.summary.identifier for item in self.application.snapshot.fragments))

    def test_restart_restores_associations_before_first_activation(self) -> None:
        self.assign()
        self.application.shutdown()
        api = FakeHotkeyApi()
        hotkey = WindowsGlobalHotkey(api, release_delay=0)
        reopened = TypeLessApplication(CaptureSession(), FakeCapture(), self.injector, hotkey, self.library)
        self.addCleanup(reopened.shutdown)
        reopened.start_services()
        self.assertEqual(2, len(api.registrations))
        binding = hotkey._bindings[0]
        reopened.request_injection(binding)
        self.assertEqual([self.first.text], self.injector.injected)
        self.assertIsNone(reopened.snapshot.selected_fragment_id)

    def test_startup_conflict_keeps_data_and_reset_retries_all_bindings(self) -> None:
        self.assign()
        self.api.blocked_keys.add(ord("K"))
        self.application.refresh_library()
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)
        self.assertEqual({}, self.api.registrations)
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.api.blocked_keys.clear()
        self.application.reset_error()
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertEqual(2, len(self.api.registrations))

    def test_stale_activation_and_error_callbacks_cannot_affect_new_registry(self) -> None:
        self.assign()
        old_activate = self.hotkey._on_shortcut
        binding = self.hotkey._bindings[0]
        generation = self.application._hotkey_generation
        self.assign("L")
        old_activate(binding)
        self.application._handle_hotkey_error(generation)
        self.assertEqual([], self.injector.injected)
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)

    def test_hotkeys_do_not_insert_while_capturing_reviewing_or_modal(self) -> None:
        self.assign()
        binding = self.hotkey._bindings[0]
        self.application.start_capture()
        self.application.request_injection(binding)
        with self.assertRaises(InvalidTransitionError):
            self.assign("L")
        self.application.stop_capture()
        self.application.request_injection(binding)
        self.application.cancel()
        with self.application.suspend_injection():
            self.application.request_injection(binding)
        self.assertEqual([], self.injector.injected)

    def test_recording_releases_registry_blocks_injection_and_restores_it(self) -> None:
        self.assign()
        binding = self.hotkey._bindings[0]
        self.assertTrue(self.application.begin_shortcut_recording())
        self.assertEqual({}, self.api.registrations)
        self.application.request_injection(binding)
        self.assertEqual([], self.injector.injected)
        self.assertTrue(self.application.finish_shortcut_recording())
        self.assertEqual({0x77, ord("K")}, {key for _, key in self.api.registrations.values()})

    def test_recording_restore_error_is_recoverable_without_losing_binding(self) -> None:
        self.assign()
        self.assertTrue(self.application.begin_shortcut_recording())
        self.api.blocked_keys.add(ord("K"))
        self.assertFalse(self.application.finish_shortcut_recording())
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.api.blocked_keys.clear()
        self.application.reset_error()
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertEqual({0x77, ord("K")}, {key for _, key in self.api.registrations.values()})

    def test_shutdown_during_reconfiguration_does_not_commit_or_leave_reservations(self) -> None:
        self.assign()
        entered, release, closing = Event(), Event(), Event()
        original_register = self.api.register_hotkey
        def register(identifier, modifiers, key):
            if key == ord("L"):
                entered.set()
                release.wait(timeout=3)
            return original_register(identifier, modifiers, key)
        self.api.register_hotkey = register
        self.application.add_listener(lambda snapshot: closing.set() if snapshot.shutting_down else None)
        results = []
        changer = Thread(target=lambda: results.append(self.assign("L")))
        closer = Thread(target=self.application.shutdown)
        changer.start()
        try:
            self.assertTrue(entered.wait(timeout=1))
            closer.start()
            self.assertTrue(closing.wait(timeout=1))
        finally:
            release.set()
            changer.join(timeout=4)
            if closer.ident is not None:
                closer.join(timeout=4)
        self.assertEqual([False], results)
        self.assertFalse(changer.is_alive() or closer.is_alive())
        self.assertEqual({}, self.api.registrations)
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)

    def test_deleted_fragment_failure_restores_binding_and_original_record(self) -> None:
        self.assign()
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute("CREATE TRIGGER reject_delete BEFORE DELETE ON fragments "
                               "BEGIN SELECT RAISE(ABORT, 'rechazo sintético'); END")
        self.application.delete_fragment(self.first.summary.identifier)
        self.assertEqual(Shortcut("K"), self.library.get(self.first.summary.identifier).summary.shortcut)
        self.assertEqual(self.first.text, self.library.get(self.first.summary.identifier).text)
        self.assertEqual({0x77, ord("K")}, {key for _, key in self.api.registrations.values()})
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)

    def test_activation_checks_persisted_binding_instead_of_inserting_stale_association(self) -> None:
        self.assign()
        old_binding = self.hotkey._bindings[0]
        self.library.assign_shortcut(self.first.summary.identifier, "Ctrl+Shift+L")
        self.application.request_injection(old_binding)
        self.assertEqual([], self.injector.injected)

    def test_bound_shortcut_does_not_reenter_an_active_insertion(self) -> None:
        self.assign()
        binding = self.hotkey._bindings[0]
        def inject(text):
            self.injector.injected.append(text)
            self.application.request_injection(binding)
        self.injector.inject = inject
        self.application.request_injection(binding)
        self.assertEqual([self.first.text], self.injector.injected)
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)

    def test_bound_shortcut_is_ignored_in_error_and_after_shutdown(self) -> None:
        self.assign()
        binding = self.hotkey._bindings[0]
        self.application._handle_hotkey_error()
        self.application.request_injection(binding)
        self.application.shutdown()
        self.application.request_injection(binding)
        self.assertEqual([], self.injector.injected)


if __name__ == "__main__":
    unittest.main()
