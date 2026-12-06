import threading
import time
from typing import Callable

from pynput.keyboard import Controller as KeyboardController, Key

from core.humanizer import Humanizer
from core.text_processor import split_for_typing
from core.timing_controller import Progress, Status


class TypingEngine:
    MIN_DELAY = 0.012

    def __init__(
        self,
        text: str,
        target_duration: float,
        humanization: str = "medium",
        progress_callback: Callable[[Progress], None] | None = None,
        completed_callback: Callable[[], None] | None = None,
        stopped_callback: Callable[[], None] | None = None,
    ) -> None:
        self.text = split_for_typing(text)
        self.target_duration = max(target_duration, 1.0)
        self.humanizer = Humanizer(humanization)
        self.progress_callback = progress_callback
        self.completed_callback = completed_callback
        self.stopped_callback = stopped_callback
        self.controller = KeyboardController()
        self._pause_event = threading.Event()
        self._pause_event.set()
        self._stop_event = threading.Event()
        self._restart_event = threading.Event()
        self._lock = threading.RLock()
        self.index = 0
        self.start_time = 0.0
        self._thread: threading.Thread | None = None

    @property
    def is_paused(self) -> bool:
        return not self._pause_event.is_set()

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> bool:
        if self.is_running or not self.text:
            return False
        self._stop_event.clear()
        self._pause_event.set()
        self.index = 0
        self.start_time = time.monotonic()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return True

    def pause(self) -> None:
        self._pause_event.clear()

    def resume(self) -> None:
        self._pause_event.set()

    def toggle_pause(self) -> bool:
        if self.is_paused:
            self.resume()
            return False
        self.pause()
        return True

    def stop(self) -> None:
        self._stop_event.set()

    def restart(self) -> bool:
        self.stop()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
        return self.start()

    def _send_char(self, char: str) -> None:
        if char == "\n":
            self.controller.press(Key.enter)
            self.controller.release(Key.enter)
        elif char == "\t":
            self.controller.press(Key.tab)
            self.controller.release(Key.tab)
        else:
            self.controller.type(char)

    def _run(self) -> None:
        total = len(self.text)
        base_delay = self.target_duration / max(total, 1)
        base_delay = max(base_delay, self.MIN_DELAY)
        self.humanizer.set_base_delay(base_delay)
        raw_delays = [
            self.humanizer.delay_for(
                char,
                self.text[index + 1] if index + 1 < total else None,
            )
            for index, char in enumerate(self.text)
        ]
        raw_total = sum(raw_delays)
        scale = self.target_duration / raw_total if raw_total > 0 else 1.0
        scaled_delays = [max(self.MIN_DELAY, delay * scale) for delay in raw_delays]
        minimum_duration = sum(scaled_delays)
        if minimum_duration > self.target_duration:
            self.target_duration = minimum_duration

        while self.index < total:
            if self._stop_event.is_set():
                if self.stopped_callback:
                    self.stopped_callback()
                return

            self._pause_event.wait()

            if self._stop_event.is_set():
                continue

            char = self.text[self.index]
            delay = scaled_delays[self.index]
            loop_start = time.monotonic()
            self._send_char(char)
            with self._lock:
                self.index += 1

            elapsed = time.monotonic() - self.start_time
            remaining_chars = total - self.index
            cps = self.index / elapsed if elapsed > 0 else 0.0
            estimated_remaining = remaining_chars / cps if cps > 0 else 0.0
            if self.progress_callback:
                status = Status.PAUSED if self.is_paused else Status.TYPING
                self.progress_callback(
                    Progress(status, self.index, total, elapsed,
                             estimated_remaining, cps)
                )

            event_wait = time.monotonic() - loop_start
            time.sleep(max(0.0, delay - event_wait))

        if not self._stop_event.is_set() and self.completed_callback:
            self.completed_callback()
