from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    READY = "Ready"
    COUNTDOWN = "Countdown"
    TYPING = "Typing"
    PAUSED = "Paused"
    COMPLETED = "Completed"
    STOPPED = "Stopped"


@dataclass
class Progress:
    status: Status
    index: int
    total: int
    elapsed: float
    remaining: float
    cps: float
