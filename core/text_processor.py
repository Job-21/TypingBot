import re


def character_count(text: str) -> int:
    return len(text.replace("\r\n", "\n").replace("\r", "\n"))


def split_for_typing(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def estimated_duration(text: str, average_cps: float) -> float:
    count = character_count(text)
    if count == 0:
        return 0.0
    return count / max(average_cps, 1.0)
