
"""Demo mode for a two-agent HR Policy Assistant."""

def run_chat():
    print("=" * 55)
    print("       TWO-AGENT HR POLICY ASSISTANT")
    print("              DEMO MODE")
    print("=" * 55)
    print("Agent 1: Policy Answering Agent")
    print("Agent 2: Answer Verification Agent")
    print("\nAsk a question or type 'exit' to quit.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() in ("exit", "quit"):
            print("\nThank you. Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        q = question.lower()

        if "casual leave" in q:
            answer = (
                "Employees are allowed 12 days of casual leave "
                "in a calendar year, proportionate to service."
            )
            source = "Section 8.2"
        elif "paternity" in q:
            answer = (
                "A maximum of 15 days of paternity leave is allowed "
                "for the first two children."
            )
            source = "Section 8.4"
        else:
            answer = (
                "The available demo policy information does not "
                "provide an answer to this question."
            )
            source = "No supporting section available"

        print("\nAgent 1 - Initial Answer:")
        print(answer)
        print("Source:", source)

        print("\nAgent 2 - Verification:")
        print("Checking the answer against the demo policy information...")
        print("Verification: APPROVED")

        print("\nFinal Answer:")
        print(answer)
        print("\n" + "-" * 55)


if __name__ == "__main__":
    run_chat()
