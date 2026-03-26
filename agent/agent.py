from __future__ import annotations

import ast
import operator
import re
from datetime import datetime
from typing import Callable

from agent.memory import Memory
from config.settings import get_settings


_BINARY_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPERATORS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_DEFAULT_PROMPT_TEMPLATE = """
Your name is Operator.
Refer to the user as {user_name}.
Keep your responses clear, concise, and useful.
""".strip()


class Agent:
    def __init__(
        self,
        *,
        user_name: str | None = None,
        system_prompt: str | None = None,
    ):
        self.last_error: str | None = None
        self.notes: list[str] = []

        settings = get_settings()
        self.user_name = str(user_name or settings.tester_name).strip() or "Tester"
        self.system_prompt_template = system_prompt
        self.system_prompt = self._build_prompt(self.user_name, system_prompt)
        self.memory = Memory(system_prompt=self.system_prompt, max_history=8)

    def ask(self, prompt: object) -> str:
        clean_prompt = str(prompt or "").strip()
        if not clean_prompt:
            return "Please write a message before sending."

        self.memory.add("user", clean_prompt)

        try:
            answer = self._respond(clean_prompt)
            self.last_error = None
        except Exception as exc:
            self.last_error = str(exc)
            answer = (
                "I hit a local error, but I am still running. Try `help` to see "
                "what I can do."
            )

        self.memory.add("assistant", answer)
        return answer

    def reset(self) -> None:
        self.notes.clear()
        self.memory.clear()

    def _respond(self, prompt: str) -> str:
        lowered = prompt.casefold()

        renamed_user = self._extract_user_name(prompt)
        if renamed_user:
            self.user_name = renamed_user
            self.system_prompt = self._build_prompt(
                self.user_name, self.system_prompt_template
            )
            self.memory.system_prompt = self.system_prompt
            return f"Nice to meet you, {self.user_name}."

        if lowered in {"help", "/help", "commands"}:
            return self._help_text()

        if lowered in {"who are you", "what are you", "about"}:
            return (
                "I am Operator, a generic chatbot for enterprise workflows "
                "running as a Python application."
            )

        if lowered in {"prompt", "show prompt", "system prompt"}:
            return self.memory.get()[0]["content"]

        if lowered in {"memory", "notes", "what do you remember"}:
            return self._show_notes()

        if lowered.startswith("remember "):
            return self._remember(prompt[9:])

        if lowered in {"time", "date", "what time is it", "what date is it"}:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if lowered in {"hi", "hello", "hey"}:
            return (
                f"Hello, {self.user_name}. I am ready. Type `help` to see "
                "local commands."
            )

        if lowered in {"who am i", "what is my name"}:
            return f"You are {self.user_name}."

        if lowered.startswith("calc "):
            return self._calculate(prompt[5:])

        if lowered.startswith("calculate "):
            return self._calculate(prompt[10:])

        if self._looks_like_expression(prompt):
            return self._calculate(prompt)

        if lowered in {"history", "recent"}:
            return self._show_recent_messages()

        return (
            "I am a generic enterprise chatbot running as a Python app, so I "
            "handle a focused set of tasks. Try `help`, `time`, `calc 2 + 2`, "
            "`remember buy milk`, `memory`, or `my name is Luismi`."
        )

    def _build_prompt(self, user_name: str, prompt_template: str | None) -> str:
        try:
            from agent.prompts import build_system_prompt
        except Exception:
            return _DEFAULT_PROMPT_TEMPLATE.format(user_name=user_name)

        try:
            return build_system_prompt(
                user_name=user_name,
                prompt_template=prompt_template,
            )
        except Exception:
            return _DEFAULT_PROMPT_TEMPLATE.format(user_name=user_name)

    def _extract_user_name(self, prompt: str) -> str | None:
        match = re.search(
            r"(?i)\b(?:my name is|call me)\s+([a-z0-9][a-z0-9 _-]{0,39})$",
            prompt.strip(),
        )
        if not match:
            return None

        return match.group(1).strip().title()

    def _remember(self, note: str) -> str:
        clean_note = note.strip()
        if not clean_note:
            return "Tell me what you want me to remember."

        self.notes.append(clean_note)
        return f"I will remember: {clean_note}"

    def _show_notes(self) -> str:
        if not self.notes:
            return "I do not have any saved notes yet."

        lines = [f"{index}. {note}" for index, note in enumerate(self.notes, start=1)]
        return "Saved notes:\n" + "\n".join(lines)

    def _show_recent_messages(self) -> str:
        conversation = self.memory.get()[1:]
        if conversation and conversation[-1]["role"] == "user":
            last_message = conversation[-1]["content"].casefold()
            if last_message in {"history", "recent"}:
                conversation = conversation[:-1]

        if not conversation:
            return "No recent conversation yet."

        recent_messages = conversation[-4:]
        lines = [
            f"{message['role'].title()}: {message['content']}"
            for message in recent_messages
        ]
        return "\n".join(lines)

    def _calculate(self, expression: str) -> str:
        clean_expression = expression.strip()
        if not clean_expression:
            return "Please provide a math expression."

        try:
            result = self._safe_eval(clean_expression)
        except Exception:
            return "I could not evaluate that expression safely."

        return f"Result: {result}"

    def _looks_like_expression(self, text: str) -> bool:
        clean_text = text.strip()
        if not clean_text or len(clean_text) > 80:
            return False

        return bool(re.fullmatch(r"[0-9\.\+\-\*\/\(\)\%\s]+", clean_text))

    def _safe_eval(self, expression: str) -> int | float:
        parsed = ast.parse(expression, mode="eval")
        result = self._eval_node(parsed.body)
        if isinstance(result, float) and result.is_integer():
            return int(result)
        return result

    def _eval_node(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)

        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return _BINARY_OPERATORS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
            operand = self._eval_node(node.operand)
            return _UNARY_OPERATORS[type(node.op)](operand)

        raise ValueError("Unsupported expression")

    def _help_text(self) -> str:
        return (
            "Local commands:\n"
            "- `help`: show this message\n"
            "- `time` or `date`: show local time\n"
            "- `calc 2 + 2`: evaluate math safely\n"
            "- `remember ...`: save a short note\n"
            "- `memory`: show saved notes\n"
            "- `my name is Luismi`: update the user name\n"
            "- `prompt`: show the active system prompt\n"
            "- `history`: show recent conversation"
        )
