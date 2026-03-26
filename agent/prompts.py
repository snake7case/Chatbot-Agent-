from __future__ import annotations


DEFAULT_USER_NAME = "Tester"

SYSTEM_PROMPT = """
Your name is Operator.
Refer to the user as {user_name}.
Keep your responses clear, concise, and useful.
""".strip()


class _SafePromptValues(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def normalize_user_name(user_name: str | None) -> str:
    clean_name = str(user_name or "").strip()
    return clean_name or DEFAULT_USER_NAME


def build_system_prompt(
    user_name: str | None = None, prompt_template: str | None = None
) -> str:
    template = str(prompt_template or SYSTEM_PROMPT).strip() or SYSTEM_PROMPT
    safe_user_name = normalize_user_name(user_name)
    values = _SafePromptValues(
        user_name=safe_user_name,
        tester_name=safe_user_name,
        user_input=safe_user_name,
        user_imput=safe_user_name,
    )

    try:
        rendered_prompt = template.format_map(values)
    except ValueError:
        rendered_prompt = template

    return rendered_prompt.strip() or SYSTEM_PROMPT.format_map(values)
