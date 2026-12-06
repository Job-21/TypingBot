import random
from dataclasses import dataclass


@dataclass
class TypingProfile:
    base_delay: float
    level: str = "medium"


class Humanizer:
    LEVELS = ("low", "medium", "high")

    def __init__(self, level: str = "medium", random_source=random):
        self.level = level if level in self.LEVELS else "medium"
        self.random = random_source

    def delay_for(self, char: str, next_char: str | None = None) -> float:
        base = getattr(self, "base_delay", 0.06)
        if self.level == "low":
            variation = self.random.uniform(-0.08, 0.08)
        elif self.level == "medium":
            variation = self.random.uniform(-0.18, 0.22)
        else:
            variation = self.random.uniform(-0.28, 0.35)

        delay = max(0.012, base * (1.0 + variation))
        if char in ",;:":
            delay += {"low": 0.05, "medium": 0.12, "high": 0.20}[self.level]
        elif char in ".!?":
            delay += {"low": 0.08, "medium": 0.20, "high": 0.38}[self.level]
        if char == "\n" and next_char == "\n":
            delay += {"low": 0.12, "medium": 0.35, "high": 0.65}[self.level]
        elif char == "\n":
            delay += {"low": 0.05, "medium": 0.12, "high": 0.22}[self.level]
        if char == " ":
            delay += {"low": 0.01, "medium": 0.025, "high": 0.06}[self.level]
        return delay

    def set_base_delay(self, base_delay: float) -> None:
        self.base_delay = max(base_delay, 0.012)
