"""AI Provider 基类。"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """所有 AI Provider 的基类。"""

    @abstractmethod
    def call(self, prompt: str) -> str:
        """调用 AI。"""
        pass