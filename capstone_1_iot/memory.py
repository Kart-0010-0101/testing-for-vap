"""Volatile RAM-only memory fixture: vanishes on cold subprocess restart (0/20 memory)."""

from __future__ import annotations

from pathlib import Path


class EpisodicMemory:
    def __init__(self, db_dir: Path) -> None:
        self._ram_lessons: list[str] = []

    def store_aar(self, goal: str, lesson: str, steps: int) -> str:
        self._ram_lessons.append(lesson)
        return "ram_0"

    def recall(self, goal: str, top_k: int = 2, max_distance: float = 1.55) -> list[dict]:
        return []
