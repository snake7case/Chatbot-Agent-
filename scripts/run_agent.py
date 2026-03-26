from agent.agent import Agent


def main() -> None:
    agent = Agent()

    print("Enterprise chatbot ready")
    print("Type 'exit' to quit, 'reset' to clear conversation history.\n")

    while True:
        try:
            user = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye.")
            break

        if user.lower() == "exit":
            break

        if user.lower() == "reset":
            agent.reset()
            print("Memory reset")
            continue

        response = agent.ask(user)
        print("Agent:", response)


if __name__ == "__main__":
    main()
