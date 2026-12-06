from time import monotonic

from pynput import mouse


class TripleClickListener:
    def __init__(self, interval: float, callback) -> None:
        self.interval = interval
        self.callback = callback
        self.clicks: list[tuple[float, int, int]] = []
        self.listener: mouse.Listener | None = None

    def start(self) -> None:
        if self.listener is not None:
            return
        self.listener = mouse.Listener(on_click=self._on_click)
        self.listener.start()

    def stop(self) -> None:
        if self.listener is not None:
            self.listener.stop()
            self.listener = None
        self.clicks.clear()

    def _on_click(self, x, y, button, pressed) -> None:
        if not pressed or button != mouse.Button.left:
            return
        now = monotonic()
        self.clicks = [item for item in self.clicks if now - item[0] <= self.interval]
        self.clicks.append((now, x, y))
        if len(self.clicks) >= 3:
            first = self.clicks[-3]
            if abs(first[1] - x) <= 12 and abs(first[2] - y) <= 12:
                self.clicks.clear()
                self.callback()
