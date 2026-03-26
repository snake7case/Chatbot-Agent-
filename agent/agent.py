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

_DEFAULT_ASSISTANT_NAME = "Operator"
_DEFAULT_SUPPORTED_COMMANDS = (
    "help / ayuda",
    "time / hora",
    "date / fecha",
    "calc <expression> / calcular <expresion>",
    "remember <note> / recuerda <nota>",
    "forget <index|note> / olvida <indice|nota>",
    "memory / memoria",
    "my name is <name> / mi nombre es <nombre>",
    "status / estado",
    "prompt / mostrar prompt",
    "history / historial",
    "reset / reiniciar",
)
_DEFAULT_PROMPT_TEMPLATE = """
You are Operator, a generic enterprise chatbot running locally as a
Python application.
Refer to the user as {user_name}.
Conversation language: {language_name} ({conversation_language}).
Keep your responses clear, concise, and useful.
Only rely on the app's built-in local capabilities.
Supported local commands: help / ayuda, time / hora, date / fecha,
calc <expression> / calcular <expresion>, remember <note> / recuerda
<nota>, forget <index|note> / olvida <indice|nota>, memory / memoria,
my name is <name> / mi nombre es <nombre>, status / estado, prompt /
mostrar prompt, history / historial, reset / reiniciar.
""".strip()

_HELP_ALIASES = {
    "help",
    "/help",
    "commands",
    "instructions",
    "ayuda",
    "instrucciones",
}
_RESET_ALIASES = {
    "reset",
    "clear",
    "clear history",
    "reiniciar",
    "limpiar",
    "borrar historial",
    "limpiar historial",
}
_ABOUT_ALIASES = {
    "who are you",
    "what are you",
    "about",
    "quien eres",
    "que eres",
    "acerca de",
}
_PROMPT_ALIASES = {
    "prompt",
    "show prompt",
    "system prompt",
    "mostrar prompt",
    "prompt del sistema",
}
_MEMORY_ALIASES = {
    "memory",
    "notes",
    "what do you remember",
    "memoria",
    "notas",
    "que recuerdas",
}
_TIME_ALIASES = {
    "time",
    "date",
    "what time is it",
    "what date is it",
    "hora",
    "fecha",
    "que hora es",
    "que fecha es",
}
_GREETING_ALIASES = {
    "hi",
    "hello",
    "hey",
    "hola",
    "buenas",
    "buenos dias",
    "buenas tardes",
    "buenas noches",
}
_WHO_AM_I_ALIASES = {
    "who am i",
    "what is my name",
    "quien soy",
    "como me llamo",
}
_HISTORY_ALIASES = {"history", "recent", "historial", "reciente"}
_STATUS_ALIASES = {"status", "estado"}
_SPANISH_DETECTION_MARKERS = (
    "hola",
    "ayuda",
    "hora",
    "fecha",
    "calcular",
    "recuerda",
    "olvida",
    "memoria",
    "historial",
    "estado",
    "reiniciar",
    "mi nombre es",
    "quien",
    "como me llamo",
    "soy ",
)
_ENGLISH_DETECTION_MARKERS = (
    "hello",
    "help",
    "instructions",
    "time",
    "date",
    "calc",
    "calculate",
    "remember",
    "forget",
    "memory",
    "history",
    "status",
    "reset",
    "my name is",
    "call me",
    "who am i",
    "who are you",
    "about",
)
_NAME_BODY_PATTERN = "([A-Za-z\\u00c0-\\u00ff0-9][A-Za-z\\u00c0-\\u00ff0-9 _'-]{0,39})$"


class Agent:
    def __init__(
        self,
        *,
        user_name: str | None = None,
        system_prompt: str | None = None,
    ):
        self.last_error: str | None = None
        self.notes: list[str] = []
        self.assistant_name = _DEFAULT_ASSISTANT_NAME
        self.supported_commands = _DEFAULT_SUPPORTED_COMMANDS
        self.conversation_language: str | None = None

        settings = get_settings()
        self.user_name = str(user_name or settings.tester_name).strip() or "Tester"
        self._load_prompt_support()
        self.system_prompt_template = system_prompt
        self.system_prompt = self._build_prompt(self.user_name, system_prompt)
        self.memory = Memory(system_prompt=self.system_prompt, max_history=8)

    def ask(self, prompt: object) -> str:
        clean_prompt = str(prompt or "").strip()
        if not clean_prompt:
            return self._message(
                "Please write a message before sending.",
                "Escribe un mensaje antes de enviarlo.",
            )

        self._maybe_lock_conversation_language(clean_prompt)
        self.memory.add("user", clean_prompt)

        try:
            answer = self._respond(clean_prompt)
            self.last_error = None
        except Exception as exc:
            self.last_error = str(exc)
            answer = self._message(
                "I hit a local error, but I am still running. Try `help` to see "
                "what I can do.",
                "He tenido un error local, pero sigo funcionando. Escribe "
                "`ayuda` para ver lo que puedo hacer.",
            )

        self.memory.add("assistant", answer)
        return answer

    def reset(self) -> None:
        self.notes.clear()
        self.conversation_language = None
        self._refresh_system_prompt()
        self.memory.clear()

    def _respond(self, prompt: str) -> str:
        lowered = prompt.casefold()

        renamed_user = self._extract_user_name(prompt)
        if renamed_user:
            self._set_user_name(renamed_user)
            return self._message(
                f"Nice to meet you, {self.user_name}.",
                f"Mucho gusto, {self.user_name}.",
            )

        if lowered in _HELP_ALIASES:
            return self._help_text()

        if lowered in _RESET_ALIASES:
            use_spanish = self._in_spanish_session()
            self.reset()
            return self._message(
                "Conversation history and saved notes cleared.",
                "He borrado el historial y las notas guardadas.",
                use_spanish,
            )

        if lowered in _ABOUT_ALIASES:
            return self._message(
                (
                    f"I am {self.assistant_name}, a generic chatbot for "
                    "enterprise workflows running as a Python application."
                ),
                (
                    f"Soy {self.assistant_name}, un chatbot generico para "
                    "entornos empresariales que funciona como una aplicacion "
                    "local de Python."
                ),
            )

        if lowered in _PROMPT_ALIASES:
            return self.memory.get()[0]["content"]

        if lowered in _MEMORY_ALIASES:
            return self._show_notes()

        if lowered == "remember" or lowered.startswith("remember "):
            return self._remember(self._strip_command_prefix(prompt, "remember"))

        if lowered == "recuerda" or lowered.startswith("recuerda "):
            return self._remember(self._strip_command_prefix(prompt, "recuerda"))

        if lowered == "forget" or lowered.startswith("forget "):
            return self._forget_note(self._strip_command_prefix(prompt, "forget"))

        if lowered == "olvida" or lowered.startswith("olvida "):
            return self._forget_note(self._strip_command_prefix(prompt, "olvida"))

        if lowered in _TIME_ALIASES:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if lowered in _GREETING_ALIASES:
            return self._message(
                (
                    f"Hello, {self.user_name}. I am {self.assistant_name}. "
                    "Type `help` to see local commands."
                ),
                (
                    f"Hola, {self.user_name}. Soy {self.assistant_name}. "
                    "Escribe `ayuda` para ver lo que puedo hacer."
                ),
            )

        if lowered in _WHO_AM_I_ALIASES:
            return self._message(
                f"You are {self.user_name}.",
                f"Eres {self.user_name}.",
            )

        if lowered == "calc" or lowered.startswith("calc "):
            return self._calculate(self._strip_command_prefix(prompt, "calc"))

        if lowered == "calculate" or lowered.startswith("calculate "):
            return self._calculate(self._strip_command_prefix(prompt, "calculate"))

        if lowered == "calcular" or lowered.startswith("calcular "):
            return self._calculate(self._strip_command_prefix(prompt, "calcular"))

        if self._looks_like_expression(prompt):
            return self._calculate(prompt)

        if lowered in _HISTORY_ALIASES:
            return self._show_recent_messages()

        if lowered in _STATUS_ALIASES:
            return self._status_text()

        return self._message(
            (
                "I am a generic enterprise chatbot running as a Python app, so "
                "I handle a focused set of tasks. Try "
                f"{self._supported_examples_text()}."
            ),
            (
                "Soy un chatbot generico para empresas que funciona como una "
                "aplicacion local de Python, asi que me centro en un conjunto "
                "concreto de tareas. Prueba "
                f"{self._supported_examples_text(spanish=True)}."
            ),
        )

    def _build_prompt(self, user_name: str, prompt_template: str | None) -> str:
        try:
            from agent.prompts import build_system_prompt

            return build_system_prompt(
                user_name=user_name,
                prompt_template=prompt_template,
                conversation_language=self.conversation_language,
            )
        except Exception:
            return _DEFAULT_PROMPT_TEMPLATE.format(
                user_name=user_name,
                conversation_language=self._language_code(),
                language_name=self._language_name(),
            )

    def _refresh_system_prompt(self) -> None:
        self.system_prompt = self._build_prompt(
            self.user_name, self.system_prompt_template
        )
        if hasattr(self, "memory"):
            self.memory.system_prompt = self.system_prompt

    def _load_prompt_support(self) -> None:
        try:
            from agent.prompts import ASSISTANT_NAME, SUPPORTED_COMMANDS
        except Exception:
            self.assistant_name = _DEFAULT_ASSISTANT_NAME
            self.supported_commands = _DEFAULT_SUPPORTED_COMMANDS
            return

        clean_assistant_name = str(ASSISTANT_NAME).strip()
        clean_commands = tuple(
            str(command).strip()
            for command in SUPPORTED_COMMANDS
            if str(command).strip()
        )
        self.assistant_name = clean_assistant_name or _DEFAULT_ASSISTANT_NAME
        self.supported_commands = clean_commands or _DEFAULT_SUPPORTED_COMMANDS

    def _set_user_name(self, user_name: str) -> None:
        self.user_name = user_name
        self._refresh_system_prompt()

    def _maybe_lock_conversation_language(self, prompt: str) -> None:
        if self.conversation_language is not None:
            return

        detected_language = self._detect_language(prompt)
        if detected_language:
            self.conversation_language = detected_language
            self._refresh_system_prompt()

    def _detect_language(self, prompt: str) -> str | None:
        lowered = prompt.casefold()
        if any(
            character in lowered
            for character in "\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00bf\u00a1"
        ):
            return "es"

        spanish_score = self._count_marker_hits(lowered, _SPANISH_DETECTION_MARKERS)
        english_score = self._count_marker_hits(lowered, _ENGLISH_DETECTION_MARKERS)

        if spanish_score > english_score:
            return "es"
        if english_score > spanish_score:
            return "en"
        return None

    def _count_marker_hits(self, lowered_prompt: str, markers: tuple[str, ...]) -> int:
        return sum(1 for marker in markers if marker in lowered_prompt)

    def _extract_user_name(self, prompt: str) -> str | None:
        clean_prompt = prompt.strip()
        english_match = re.search(
            rf"(?i)\b(?:my name is|call me|i am)\s+{_NAME_BODY_PATTERN}",
            clean_prompt,
        )
        if english_match:
            return english_match.group(1).strip().title()

        spanish_match = re.search(
            rf"(?i)\b(?:mi nombre es|llamame|soy)\s+{_NAME_BODY_PATTERN}",
            clean_prompt,
        )
        if spanish_match:
            return spanish_match.group(1).strip().title()

        return None

    def _remember(self, note: str) -> str:
        clean_note = note.strip()
        if not clean_note:
            return self._message(
                "Tell me what you want me to remember.",
                "Dime que quieres que recuerde.",
            )

        self.notes.append(clean_note)
        return self._message(
            f"I will remember: {clean_note}",
            f"Lo guardo: {clean_note}",
        )

    def _forget_note(self, target: str) -> str:
        clean_target = target.strip()
        if not clean_target:
            return self._message(
                "Tell me which note to remove by number or text.",
                "Dime que nota quieres borrar, por numero o por texto.",
            )

        if not self.notes:
            return self._message(
                "I do not have any saved notes yet.",
                "Todavia no tengo notas guardadas.",
            )

        removed_note: str | None = None
        if clean_target.isdigit():
            index = int(clean_target) - 1
            if 0 <= index < len(self.notes):
                removed_note = self.notes.pop(index)
        else:
            for index, note in enumerate(self.notes):
                if note.casefold() == clean_target.casefold():
                    removed_note = self.notes.pop(index)
                    break

        if removed_note is None:
            return self._message(
                "I could not find that saved note.",
                "No encuentro esa nota guardada.",
            )

        return self._message(
            f"Removed note: {removed_note}",
            f"He eliminado esta nota: {removed_note}",
        )

    def _show_notes(self) -> str:
        if not self.notes:
            return self._message(
                "I do not have any saved notes yet.",
                "Todavia no tengo notas guardadas.",
            )

        lines = [f"{index}. {note}" for index, note in enumerate(self.notes, start=1)]
        header = self._message("Saved notes:", "Notas guardadas:")
        return header + "\n" + "\n".join(lines)

    def _show_recent_messages(self) -> str:
        conversation = self.memory.recent(5)
        if conversation and conversation[-1]["role"] == "user":
            last_message = conversation[-1]["content"].casefold()
            if last_message in _HISTORY_ALIASES:
                conversation = conversation[:-1]

        if not conversation:
            return self._message(
                "No recent conversation yet.",
                "Todavia no hay conversacion reciente.",
            )

        conversation = conversation[-4:]
        role_labels = {"user": "User", "assistant": "Assistant"}
        if self._in_spanish_session():
            role_labels = {"user": "Usuario", "assistant": "Asistente"}

        lines = [
            f"{role_labels[message['role']]}: {message['content']}"
            for message in conversation
        ]
        return "\n".join(lines)

    def _status_text(self) -> str:
        note_count = len(self.notes)
        message_count = len(self.memory.history)
        if self._in_spanish_session():
            return (
                f"Asistente: {self.assistant_name}\n"
                f"Usuario: {self.user_name}\n"
                f"Idioma de conversacion: {self._language_name(True)}\n"
                f"Notas guardadas: {note_count}\n"
                f"Mensajes recientes: {message_count}"
            )

        return (
            f"Assistant: {self.assistant_name}\n"
            f"User: {self.user_name}\n"
            f"Conversation language: {self._language_name()}\n"
            f"Saved notes: {note_count}\n"
            f"Recent messages: {message_count}"
        )

    def _calculate(self, expression: str) -> str:
        clean_expression = expression.strip()
        if not clean_expression:
            return self._message(
                "Please provide a math expression.",
                "Escribe una expresion matematica.",
            )

        try:
            result = self._safe_eval(clean_expression)
        except Exception:
            return self._message(
                "I could not evaluate that expression safely.",
                "No he podido evaluar esa expresion de forma segura.",
            )

        return self._message(f"Result: {result}", f"Resultado: {result}")

    def _looks_like_expression(self, text: str) -> bool:
        clean_text = text.strip()
        if not clean_text or len(clean_text) > 80:
            return False

        return bool(re.fullmatch(r"[0-9\.\+\-\*\/\(\)\%\s]+", clean_text))

    def _strip_command_prefix(self, text: str, command: str) -> str:
        clean_text = text.strip()
        if clean_text.casefold() == command.casefold():
            return ""

        return clean_text[len(command) :].strip()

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

    def _supported_examples_text(self, spanish: bool = False) -> str:
        if spanish:
            examples = (
                "`ayuda`",
                "`hora`",
                "`calcular 2 + 2`",
                "`recuerda comprar leche`",
                "`mi nombre es Alex`",
            )
            return ", ".join(examples)

        examples = (
            "`help`",
            "`time`",
            "`calc 2 + 2`",
            "`remember buy milk`",
            "`my name is Alex`",
        )
        return ", ".join(examples)

    def _help_text(self) -> str:
        if self._in_spanish_session():
            return (
                "Comandos locales:\n"
                "- `ayuda`: muestra esta ayuda\n"
                "- `hora` o `fecha`: muestra la hora o la fecha local\n"
                "- `calcular 2 + 2`: resuelve una operacion de forma segura\n"
                "- `recuerda <nota>`: guarda una nota\n"
                "- `olvida 1`: elimina una nota guardada\n"
                "- `memoria`: muestra las notas guardadas\n"
                "- `mi nombre es <nombre>`: actualiza el nombre del usuario\n"
                "- `estado`: muestra el estado actual del chatbot\n"
                "- `mostrar prompt`: enseña el prompt activo\n"
                "- `historial`: muestra la conversacion reciente\n"
                "- `reiniciar`: borra notas e historial"
            )

        return (
            "Local commands:\n"
            "- `help`: show this message\n"
            "- `time` or `date`: show local time or date\n"
            "- `calc 2 + 2`: evaluate math safely\n"
            "- `remember <note>`: save a note\n"
            "- `forget 1`: remove a saved note\n"
            "- `memory`: list saved notes\n"
            "- `my name is <name>`: update the user\n"
            "- `status`: show the chatbot state\n"
            "- `prompt`: show the active system prompt\n"
            "- `history`: show recent conversation\n"
            "- `reset`: clear notes and history"
        )

    def _language_code(self) -> str:
        return self.conversation_language or "auto"

    def _language_name(self, spanish: bool = False) -> str:
        if self.conversation_language == "es":
            return "Espanol" if spanish else "Spanish"
        if self.conversation_language == "en":
            return "Ingles" if spanish else "English"
        return "Automatico" if spanish else "Auto"

    def _in_spanish_session(self) -> bool:
        return self.conversation_language == "es"

    def _message(
        self,
        english: str,
        spanish: str,
        use_spanish: bool | None = None,
    ) -> str:
        if use_spanish is None:
            use_spanish = self._in_spanish_session()
        return spanish if use_spanish else english
