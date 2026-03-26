from __future__ import annotations

from agent.agent import Agent
from agent.memory import Memory
from agent.prompts import build_system_prompt


def test_memory_clear_keeps_system_prompt() -> None:
    memory = Memory(system_prompt="System message", max_history=4)

    memory.add("user", "Hello")
    memory.add("assistant", "Hi")
    memory.clear()

    assert memory.get() == [{"role": "system", "content": "System message"}]


def test_build_system_prompt_supports_tester_name_placeholder() -> None:
    prompt = build_system_prompt(
        user_name="Alex",
        prompt_template="Refer to the user as {tester_name}.",
    )

    assert prompt == "Refer to the user as Alex."


def test_build_system_prompt_survives_invalid_formatting() -> None:
    prompt = build_system_prompt(
        user_name="Alex",
        prompt_template="Refer to the user as {user_name",
    )

    assert prompt == "Refer to the user as {user_name"


def test_build_system_prompt_supports_additional_instruction_placeholders() -> None:
    prompt = build_system_prompt(
        user_name="Alex",
        prompt_template=(
            "{assistant_name} runs {app_name} in {language_name} with "
            "{supported_commands}."
        ),
        conversation_language="es",
    )

    assert "Operator runs First Agent" in prompt
    assert "Spanish" in prompt
    assert "help" in prompt


def test_agent_handles_blank_message() -> None:
    agent = Agent(user_name="Masterkey")

    assert agent.ask("   ") == "Please write a message before sending."


def test_agent_supports_safe_calculation() -> None:
    agent = Agent(user_name="Masterkey")

    assert agent.ask("calc 2 + 3 * 4") == "Result: 14"


def test_agent_remembers_notes() -> None:
    agent = Agent(user_name="Masterkey")

    remember_response = agent.ask("remember buy milk")
    memory_response = agent.ask("memory")

    assert remember_response == "I will remember: buy milk"
    assert "1. buy milk" in memory_response


def test_agent_updates_user_name() -> None:
    agent = Agent(user_name="Tester")

    response = agent.ask("my name is alex")

    assert response == "Nice to meet you, Alex."
    assert agent.user_name == "Alex"
    assert "Alex" in agent.memory.get()[0]["content"]


def test_agent_shows_recent_history() -> None:
    agent = Agent(user_name="Tester")

    agent.ask("remember apples")
    agent.ask("calc 1 + 1")
    history = agent.ask("history")

    assert "User: remember apples" in history
    assert "Assistant: Result: 2" in history
    assert "User: history" not in history


def test_agent_fallback_message_is_stable() -> None:
    agent = Agent(user_name="Tester")

    response = agent.ask("write me a poem")

    assert "generic enterprise chatbot" in response


def test_agent_reset_command_clears_notes_and_history() -> None:
    agent = Agent(user_name="Tester")

    agent.ask("remember apples")
    response = agent.ask("reset")

    assert response == "Conversation history and saved notes cleared."
    assert agent.notes == []
    assert agent.ask("memory") == "I do not have any saved notes yet."


def test_agent_instructions_alias_matches_help() -> None:
    agent = Agent(user_name="Tester")

    assert agent.ask("instructions") == agent.ask("help")


def test_agent_supports_spanish_name_and_memory_commands() -> None:
    agent = Agent(user_name="Tester")

    rename_response = agent.ask("mi nombre es alex")
    remember_response = agent.ask("recuerda comprar leche")
    memory_response = agent.ask("memoria")

    assert rename_response == "Mucho gusto, Alex."
    assert remember_response == "Lo guardo: comprar leche"
    assert "1. comprar leche" in memory_response


def test_agent_supports_status_and_forget_commands() -> None:
    agent = Agent(user_name="Tester")

    agent.ask("remember apples")
    status_response = agent.ask("status")
    forget_response = agent.ask("forget 1")

    assert "Saved notes: 1" in status_response
    assert forget_response == "Removed note: apples"


def test_agent_locks_spanish_from_first_message() -> None:
    agent = Agent(user_name="Tester")

    greeting = agent.ask("hola")
    help_response = agent.ask("help")

    assert greeting.startswith("Hola, Tester.")
    assert agent.conversation_language == "es"
    assert help_response.startswith("Comandos locales:")


def test_agent_locks_english_from_first_message_even_for_spanish_command() -> None:
    agent = Agent(user_name="Tester")

    greeting = agent.ask("hello")
    help_response = agent.ask("ayuda")

    assert greeting.startswith("Hello, Tester.")
    assert agent.conversation_language == "en"
    assert help_response.startswith("Local commands:")


def test_agent_reset_clears_language_lock() -> None:
    agent = Agent(user_name="Tester")

    agent.ask("hola")
    agent.ask("reiniciar")

    assert agent.conversation_language is None
