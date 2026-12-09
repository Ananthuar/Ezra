
import json

from backend.tools.registry import EzraToolRegistry
from backend.core.tool_selector import EzraToolSelector


def main():

    registry = EzraToolRegistry()
    selector = EzraToolSelector(registry)

    print("=" * 50)
    print("EZRA - INTELLIGENT TOOL SELECTOR")
    print("=" * 50)

    print("Selection-only mode.")
    print("No system actions will be executed.")
    print("Type /exit to quit.")

    while True:

        try:

            question = input("\nYou: ").strip()

            if not question:
                continue

            if question.lower() == "/exit":
                break

            result = selector.select(question)

            print(
                json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False,
                )
            )

        except (KeyboardInterrupt, EOFError):

            print("\nTest completed.")
            break


if __name__ == "__main__":
    main()
