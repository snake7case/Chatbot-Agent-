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
        user_name="Luismi",
        prompt_template="Refer to the user as {tester_name}.",
    )

    assert prompt == "Refer to the user as Luismi."


def test_build_system_prompt_survives_invalid_formatting() -> None:
    prompt = build_system_prompt(
        user_name="Luismi",
        prompt_template="Refer to the user as {user_name",
    )

    assert prompt == "Refer to the user as {user_name"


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

    response = agent.ask("my name is luismi")

    assert response == "Nice to meet you, Luismi."
    assert agent.user_name == "Luismi"
    assert "Luismi" in agent.memory.get()[0]["content"]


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
