from agent.agent import Agent


def main() -> None:
    agent = Agent()

    print("Enterprise chatbot ready.")
    print("Type 'help' to see commands. Type 'exit' to quit.\n")

    while True:
        try:
            user = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBye.")
            break

        if user.lower() == "exit":
            break

        response = agent.ask(user)
        print("Agent:", response)


if __name__ == "__main__":
    main()
