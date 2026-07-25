from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str | None = None,
        temperature: float | None = None,
        timeout: int | None = None,
    ) -> str:
        ...
