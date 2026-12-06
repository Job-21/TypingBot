import json
from pathlib import Path


DEFAULTS = {
    "activation_shortcut": "ctrl+alt+t",
    "pause_shortcut": "f9",
    "stop_shortcut": "esc",
    "target_duration": 30.0,
    "humanization": "medium",
    "countdown": 3,
    "triple_click": False,
    "triple_click_interval": 0.8,
    "start_minimized": False,
    "sound_notifications": True,
    "window_width": 1100,
    "window_height": 760,
}


class Settings:
    def __init__(self, path: Path | None = None) -> None:
        app_data = Path.home() / "AppData" / "Roaming" / "HumanTypingAutomation"
        self.path = path or app_data / "settings.json"

    def load(self) -> dict:
        values = dict(DEFAULTS)
        try:
            if self.path.exists():
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    values.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass
        return values

    def save(self, values: dict) -> bool:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            data = dict(DEFAULTS)
            data.update(values)
            self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return True
        except OSError:
            return False
