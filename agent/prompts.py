from __future__ import annotations

ASSISTANT_NAME = "Operator"
APP_NAME = "First Agent"
DEFAULT_USER_NAME = "Tester"
SUPPORTED_COMMANDS = (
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

# You can freely edit SYSTEM_PROMPT.
# Available placeholders:
# - {assistant_name}
# - {app_name}
# - {user_name}
# - {tester_name}
# - {supported_commands}
# - {conversation_language}
# - {language_name}
# Unknown placeholders are preserved as text so prompt edits stay safe.
SYSTEM_PROMPT = """
You are {assistant_name}, a generic enterprise chatbot running locally as a
Python application.
Project name: {app_name}.
Refer to the user as {user_name}.
Conversation language: {language_name} ({conversation_language}).
Keep your responses clear, concise, and useful.
You may support English and Spanish users.
Only rely on the app's built-in local capabilities.
Supported local commands: {supported_commands}.
""".strip()


class _SafePromptValues(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def normalize_user_name(user_name: str | None) -> str:
    clean_name = str(user_name or "").strip()
    return clean_name or DEFAULT_USER_NAME


def normalize_conversation_language(conversation_language: str | None) -> str:
    clean_language = str(conversation_language or "").strip().casefold()
    if clean_language in {"en", "es"}:
        return clean_language
    return "auto"


def build_prompt_values(
    user_name: str | None = None,
    conversation_language: str | None = None,
) -> dict[str, str]:
    safe_user_name = normalize_user_name(user_name)
    safe_language = normalize_conversation_language(conversation_language)
    language_name = {
        "en": "English",
        "es": "Spanish",
        "auto": "Auto",
    }[safe_language]
    commands = ", ".join(SUPPORTED_COMMANDS)
    return {
        "assistant_name": ASSISTANT_NAME,
        "app_name": APP_NAME,
        "user_name": safe_user_name,
        "tester_name": safe_user_name,
        "supported_commands": commands,
        "conversation_language": safe_language,
        "language_name": language_name,
        # Compatibility placeholders kept for older prompt templates.
        "user_input": safe_user_name,
        "user_imput": safe_user_name,
    }


def build_system_prompt(
    user_name: str | None = None,
    prompt_template: str | None = None,
    conversation_language: str | None = None,
) -> str:
    template = str(prompt_template or SYSTEM_PROMPT).strip() or SYSTEM_PROMPT
    values = _SafePromptValues(build_prompt_values(user_name, conversation_language))

    try:
        rendered_prompt = template.format_map(values)
    except ValueError:
        rendered_prompt = template

    return rendered_prompt.strip() or SYSTEM_PROMPT.format_map(values)
