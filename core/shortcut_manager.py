import threading
from typing import Callable

import keyboard


class ShortcutManager:
    def __init__(self) -> None:
        self._hooks: list[int] = []
        self._hotkey_lock = threading.RLock()

    def register(self, shortcut: str, callback: Callable[[], None]) -> bool:
        if not shortcut.strip():
            return False
        try:
            with self._hotkey_lock:
                try:
                    keyboard.remove_all_hotkeys()
                except (AttributeError, RuntimeError):
                    pass
                self._hooks.clear()
                hook = keyboard.add_hotkey(shortcut, callback, suppress=False)
                self._hooks.append(hook)
            return True
        except (ValueError, TypeError):
            return False

    def register_multiple(self, bindings: dict[str, Callable[[], None]]) -> bool:
        success = True
        try:
            try:
                keyboard.remove_all_hotkeys()
            except (AttributeError, RuntimeError):
                pass
            self._hooks.clear()
            for shortcut, callback in bindings.items():
                if shortcut.strip():
                    keyboard.add_hotkey(shortcut, callback, suppress=False)
        except (ValueError, TypeError):
            success = False
        return success

    def unregister_all(self) -> None:
        try:
            keyboard.remove_all_hotkeys()
        except (AttributeError, RuntimeError):
            pass
        self._hooks.clear()
