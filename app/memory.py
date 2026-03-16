from collections import deque
from typing import Deque, Dict, List

from .config import settings


class ConversationMemory:
    """Keeps only the last N chat messages for lightweight context."""

    def __init__(self, max_messages: int = settings.max_memory_messages) -> None:
        self._messages: Deque[Dict[str, str]] = deque(maxlen=max_messages)

    def add_message(self, role: str, content: str) -> None:
        self._messages.append({"role": role, "content": content})

    def get_messages(self) -> List[Dict[str, str]]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()
