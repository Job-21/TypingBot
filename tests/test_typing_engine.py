import time

from core.typing_engine import TypingEngine


class MockKeyboard:
    def __init__(self):
        self.sent = []

    def type(self, char):
        self.sent.append(char)

    def press(self, key):
        self.sent.append(key)

    def release(self, key):
        pass


def test_typing_short_sentence():
    engine = TypingEngine("Hello", 1.0)
    engine.controller = MockKeyboard()
    assert engine.start()
    while engine.is_running:
        time.sleep(0.01)
    assert "".join(engine.controller.sent) == "Hello"


def test_pause_and_resume_preserves_position():
    engine = TypingEngine("abcdefgh", 2.0)
    engine.controller = MockKeyboard()
    assert engine.start()
    time.sleep(0.03)
    engine.pause()
    position = engine.index
    time.sleep(0.05)
    assert engine.index == position
    engine.resume()
    while engine.is_running:
        time.sleep(0.01)
    assert "".join(engine.controller.sent) == "abcdefgh"


def test_stop_ends_session():
    engine = TypingEngine("a" * 100, 30.0)
    engine.controller = MockKeyboard()
    assert engine.start()
    engine.stop()
    while engine.is_running:
        time.sleep(0.01)
    assert engine.index < 100
