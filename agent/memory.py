from __future__ import annotations


class Memory:
    def __init__(self, system_prompt: str, max_history: int = 6):
        if max_history < 2:
            raise ValueError("max_history must be at least 2")

        self.system_prompt = str(system_prompt).strip()
        self.max_history = max_history
        self.history: list[dict[str, str]] = []

    def add(self, role: str, content: str) -> None:
        if role not in {"user", "assistant"}:
            raise ValueError("role must be either 'user' or 'assistant'")

        clean_content = str(content).strip()
        if not clean_content:
            return

        self.history.append({"role": role, "content": clean_content})

        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history :]

    def get(self) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self.system_prompt},
            *[message.copy() for message in self.history],
        ]

    def recent(self, limit: int) -> list[dict[str, str]]:
        if limit < 1:
            return []

        return [message.copy() for message in self.history[-limit:]]

    def clear(self) -> None:
        self.history.clear()
