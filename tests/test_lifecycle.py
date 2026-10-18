from threading import Event, Thread
import unittest
from unittest.mock import patch

from pynput import keyboard

from tests.test_application import FakeCapture, FakeHotkey, FakeInjector
from tests.test_windows_hotkey import FakeHotkeyApi
from typeless.adapters.pynput_keyboard import PynputKeyboardCapture, _QUEUE_STOP
from typeless.adapters.windows_hotkey import WindowsGlobalHotkey
from typeless.application import TypeLessApplication
from typeless.domain import CaptureSession, InputEvent, SessionState


class ApplicationLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.capture = FakeCapture()
        self.injector = FakeInjector()
        self.hotkey = FakeHotkey()
        self.application = TypeLessApplication(CaptureSession(), self.capture, self.injector, self.hotkey)

    def approve(self) -> None:
        self.application.start_capture()
        self.application.stop_capture()
        self.application.approve_review("fragmento sintético")

    def test_capture_error_stops_listener(self) -> None:
        self.application.start_capture()
        self.capture.on_error()
        self.assertFalse(self.capture.active)
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)

    def test_old_capture_callbacks_cannot_enter_new_session(self) -> None:
        self.application.start_capture()
        old_callback = self.capture.on_event
        old_error = self.capture.on_error
        self.application.cancel()
        self.application.start_capture()
        old_callback(InputEvent.character("x"))
        old_error()
        self.assertEqual("", self.application.snapshot.current_text)
        self.assertEqual(SessionState.CAPTURING_SAFE, self.application.snapshot.state)

    def test_shutdown_discards_buffer_and_rejects_late_injection(self) -> None:
        self.approve()
        self.application.shutdown()
        self.application.request_injection()
        self.assertEqual([], self.injector.injected)
        self.assertFalse(self.application.snapshot.fragment_available)

    def test_error_during_injection_is_not_overwritten_by_completion(self) -> None:
        self.approve()
        self.injector.inject = lambda text: self.application._handle_hotkey_error()
        self.application.request_injection()
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)

    def test_shutdown_is_idempotent_and_clears_active_capture(self) -> None:
        self.application.start_capture()
        self.capture.emit(InputEvent.character("x"))
        self.application.shutdown()
        self.application.shutdown()
        self.assertEqual("", self.application.snapshot.current_text)
        self.assertFalse(self.capture.active)

    def test_reset_retries_failed_hotkey_registration(self) -> None:
        attempts = []
        def start(on_activate, on_error):
            attempts.append(True)
            if len(attempts) == 1:
                raise RuntimeError("conflicto sintético")
            self.hotkey.active = True
        self.hotkey.start = start
        self.application.start_services()
        self.application.reset_error()
        self.assertEqual(2, len(attempts))
        self.assertTrue(self.hotkey.active)

    def test_failed_cleanup_keeps_error_until_resources_are_released(self) -> None:
        self.application.start_capture()
        original_stop = self.capture.stop
        self.capture.stop = lambda: (_ for _ in ()).throw(RuntimeError("fallo sintético"))
        self.capture.on_error()
        self.application.reset_error()
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)
        self.capture.stop = original_stop
        self.application.reset_error()
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertFalse(self.capture.active)

    def test_insertion_is_suspended_during_modal_operations(self) -> None:
        self.approve()
        with self.application.suspend_injection():
            self.application.request_injection()
        self.assertEqual([], self.injector.injected)
        self.application.request_injection()
        self.assertEqual(1, len(self.injector.injected))

    def test_shutdown_waits_for_in_flight_insertion(self) -> None:
        self.approve()
        entered, release, stopping = Event(), Event(), Event()
        results = []
        def inject(text):
            entered.set()
            release.wait(timeout=3)
        self.injector.inject = inject
        original_stop = self.capture.stop
        def stop():
            original_stop()
            stopping.set()
        self.capture.stop = stop
        injector_thread = Thread(target=self.application.request_injection)
        closer_thread = Thread(target=lambda: results.append(self.application.shutdown()))
        injector_thread.start()
        try:
            self.assertTrue(entered.wait(timeout=1))
            closer_thread.start()
            self.assertTrue(stopping.wait(timeout=1))
            self.assertEqual([], results)
        finally:
            release.set()
            injector_thread.join(timeout=3)
            if closer_thread.ident is not None:
                closer_thread.join(timeout=3)
        self.assertEqual([True], results)
        self.assertFalse(injector_thread.is_alive())

    def test_one_hundred_capture_review_injection_cycles(self) -> None:
        for _ in range(100):
            self.approve()
            self.application.request_injection()
            self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
            self.assertFalse(self.capture.active)
        self.assertEqual(100, len(self.injector.injected))

    def test_failing_snapshot_consumer_stops_capture_without_escaping(self) -> None:
        def listener(snapshot):
            if snapshot.state is SessionState.CAPTURING_SAFE:
                raise RuntimeError("marcador sintético")
        self.application.add_listener(listener)
        self.application.start_capture()
        self.assertEqual(SessionState.ERROR, self.application.snapshot.state)
        self.assertFalse(self.capture.active)
        self.assertNotIn("marcador sintético", self.application.snapshot.error_message)

    def test_shutdown_cannot_leave_a_concurrent_start_running(self) -> None:
        starting, release, closing = Event(), Event(), Event()
        original_start = self.capture.start
        results = []
        def start(on_event, on_error):
            starting.set()
            release.wait(timeout=3)
            original_start(on_event, on_error)
        self.capture.start = start
        self.application.add_listener(lambda snapshot: closing.set() if snapshot.shutting_down else None)
        starter = Thread(target=self.application.start_capture)
        closer = Thread(target=lambda: results.append(self.application.shutdown()))
        starter.start()
        try:
            self.assertTrue(starting.wait(timeout=1))
            closer.start()
            self.assertTrue(closing.wait(timeout=1))
            self.assertEqual([], results)
        finally:
            release.set()
            starter.join(timeout=3)
            if closer.ident is not None:
                closer.join(timeout=3)
        self.assertEqual([True], results)
        self.assertFalse(self.capture.active)
        self.assertFalse(starter.is_alive())

    def test_invalid_mode_never_becomes_total_control(self) -> None:
        with self.assertRaises(ValueError):
            self.application.start_capture(None)
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)
        self.assertFalse(self.capture.active)

    def test_shutdown_waits_for_concurrent_hotkey_start(self) -> None:
        starting, release, closing = Event(), Event(), Event()
        results = []
        original_start = self.hotkey.start
        def start(on_activate, on_error):
            starting.set()
            release.wait(timeout=3)
            original_start(on_activate, on_error)
        self.hotkey.start = start
        self.application.add_listener(lambda snapshot: closing.set() if snapshot.shutting_down else None)
        starter = Thread(target=self.application.start_services)
        closer = Thread(target=lambda: results.append(self.application.shutdown()))
        starter.start()
        try:
            self.assertTrue(starting.wait(timeout=1))
            closer.start()
            self.assertTrue(closing.wait(timeout=1))
            self.assertEqual([], results)
        finally:
            release.set()
            starter.join(timeout=3)
            if closer.ident is not None:
                closer.join(timeout=3)
        self.assertEqual([True], results)
        self.assertFalse(self.hotkey.active)
        self.assertFalse(starter.is_alive())

    def test_reset_cannot_reopen_capture_while_failed_injection_is_running(self) -> None:
        self.approve()
        failed, release = Event(), Event()
        def inject(text):
            self.application._handle_hotkey_error()
            failed.set()
            release.wait(timeout=3)
        self.injector.inject = inject
        worker = Thread(target=self.application.request_injection)
        worker.start()
        try:
            self.assertTrue(failed.wait(timeout=1))
            self.application.reset_error()
            self.application.request_injection()
            self.assertEqual(SessionState.ERROR, self.application.snapshot.state)
            self.assertFalse(self.capture.active)
        finally:
            release.set()
            worker.join(timeout=3)
        self.assertFalse(worker.is_alive())
        self.application.reset_error()
        self.assertEqual(SessionState.IDLE, self.application.snapshot.state)


class SimulatedListener(Thread):
    def __init__(self, on_press, on_release, suppress=False, fail_start=False) -> None:
        super().__init__(daemon=True)
        self.on_press = on_press
        self.on_release = on_release
        self.fail_start = fail_start
        self.done = Event()

    def start(self) -> None:
        if self.fail_start:
            raise RuntimeError("fallo de arranque sintético")
        super().start()

    def run(self) -> None:
        self.done.wait()

    def stop(self) -> None:
        self.done.set()


class CaptureLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.capture = PynputKeyboardCapture()
        self.addCleanup(self.cleanup_capture)

    def cleanup_capture(self) -> None:
        worker = self.capture._worker
        event_queue = self.capture._event_queue
        try:
            self.capture.stop()
        except RuntimeError:
            if event_queue is not None:
                event_queue.put(_QUEUE_STOP)
            if worker is not None and worker.ident is not None:
                worker.join(timeout=1)

    def test_failed_start_does_not_leave_dispatcher_alive(self) -> None:
        with patch("typeless.adapters.pynput_keyboard.keyboard.Listener", side_effect=lambda **kw: SimulatedListener(**kw, fail_start=True)):
            with self.assertRaises(RuntimeError):
                self.capture.start(lambda event: None, lambda: None)
        worker = self.capture._worker
        self.assertTrue(worker is None or not worker.is_alive())

    def test_old_listener_callback_cannot_record_in_new_capture(self) -> None:
        events = []
        with patch("typeless.adapters.pynput_keyboard.keyboard.Listener", side_effect=SimulatedListener):
            self.capture.start(events.append, lambda: None)
            old_callback = self.capture._listener.on_press
            self.capture.stop()
            self.capture.start(events.append, lambda: None)
            old_callback(keyboard.KeyCode.from_char("x"))
            self.capture.stop()
        self.assertEqual([], events)

    def test_callback_exception_is_contained_and_reports_generic_failure(self) -> None:
        failed = Event()
        with patch("typeless.adapters.pynput_keyboard.keyboard.Listener", side_effect=SimulatedListener):
            self.capture.start(lambda event: None, failed.set)
            with patch("typeless.adapters.pynput_keyboard.key_to_event", side_effect=RuntimeError("marcador sintético")):
                self.capture._listener.on_press(keyboard.KeyCode.from_char("x"))
            self.assertTrue(failed.wait(timeout=1))

    def test_stop_drains_already_accepted_events(self) -> None:
        events = []
        with patch("typeless.adapters.pynput_keyboard.keyboard.Listener", side_effect=SimulatedListener):
            self.capture.start(events.append, lambda: None)
            self.capture._listener.on_press(keyboard.KeyCode.from_char("a"))
            self.capture._listener.on_press(keyboard.KeyCode.from_char("b"))
            self.capture.stop()
        self.assertEqual(["a", "b"], [event.value for event in events])


class HotkeyLifecycleTests(unittest.TestCase):
    def test_stop_interrupts_release_delay_without_activation(self) -> None:
        api = FakeHotkeyApi()
        activated = Event()
        delay_entered = Event()
        original_get_message = api.get_message
        def get_message():
            result = original_get_message()
            if result[1] == 0x0312:
                delay_entered.set()
            return result
        api.get_message = get_message
        hotkey = WindowsGlobalHotkey(api=api, release_delay=0.10)
        hotkey.start(activated.set, lambda: None)
        self.addCleanup(hotkey.stop)
        api.emit_hotkey()
        self.assertTrue(delay_entered.wait(timeout=1))
        hotkey.stop()
        self.assertFalse(activated.is_set())

    def test_registration_exception_is_reported_without_orphan_thread(self) -> None:
        api = FakeHotkeyApi()
        api.register_hotkey = lambda *args: (_ for _ in ()).throw(OSError("fallo sintético"))
        hotkey = WindowsGlobalHotkey(api=api, release_delay=0)
        with self.assertRaisesRegex(RuntimeError, "registrar"):
            hotkey.start(lambda: None, lambda: None)
        self.assertIsNone(hotkey._thread)

    def test_message_loop_failure_releases_registration(self) -> None:
        api = FakeHotkeyApi()
        failed = Event()
        api.get_message = lambda: (_ for _ in ()).throw(OSError("fallo sintético"))
        hotkey = WindowsGlobalHotkey(api=api, release_delay=0)
        hotkey.start(lambda: None, failed.set)
        self.assertTrue(failed.wait(timeout=1))
        hotkey.stop()
        self.assertTrue(api.unregistered)


if __name__ == "__main__":
    unittest.main()
