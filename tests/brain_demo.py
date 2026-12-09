
from backend.core.personal_brain import EzraPersonalBrain
from backend.core.personality import get_greeting
from backend.voice.speaker import EzraSpeaker


def main():

    brain = EzraPersonalBrain()
    speaker = EzraSpeaker()

    def respond(text):

        print(f"\nEzra: {text}")

        speaker.speak(
            text,
            provider=brain.provider,
            intelligent=not bool(
                brain.pending_confirmation
            ),
        )

    print("=" * 50)
    print("EZRA - PERSONAL INTELLIGENT AGENT")
    print("=" * 50)

    print("Provider:", brain.provider)
    print("Registered tools:", len(brain.registry.tools))
    print("Voice:", speaker.voice)
    print("Speech formatter: Enabled")
    print("User:", brain.profile.name or "Not configured")

    print("\nCommands:")
    print("/confirm - Approve pending action")
    print("/cancel  - Cancel pending action")
    print("/mute    - Disable voice")
    print("/unmute  - Enable voice")
    print("/speech  - Show last spoken response")
    print("/exit    - Exit testing")

    greeting = get_greeting().rstrip(".")

    if brain.profile.address:

        greeting += f", {brain.profile.address}"

    respond(greeting + ".")

    if not brain.profile.name:

        respond(
            "Welcome to Ezra. "
            "What should I call you?"
        )

    try:

        while True:

            question = input("\nYou: ").strip()

            if not question:
                continue

            command = question.lower()

            if command == "/exit":

                brain.cancel_pending()

                respond(
                    brain.address("Goodbye, sir.")
                )

                break

            if command == "/mute":

                brain.cancel_pending()
                speaker.disable()

                print("Ezra: Voice disabled.")
                continue

            if command == "/unmute":

                brain.cancel_pending()
                speaker.enable()

                respond("Voice enabled.")
                continue

            if command == "/speech":

                brain.cancel_pending()

                print(
                    "\nSpoken response:",
                    speaker.last_spoken_text,
                )

                continue

            try:

                response = brain.ask(
                    question,
                    source="text",
                )

                respond(response)

            except Exception as error:

                brain.cancel_pending()

                print(
                    f"Error: {type(error).__name__}"
                )

    except (KeyboardInterrupt, EOFError):

        print("\nTesting stopped.")

    finally:

        brain.cancel_pending()
        brain.registry.permissions.cancel_all()


if __name__ == "__main__":

    main()
