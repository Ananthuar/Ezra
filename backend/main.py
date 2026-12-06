from backend.core.brain import EzraBrain
from backend.core.personality import (
    NAME,
    TAGLINE,
    VERSION,
    get_greeting
)
from backend.voice.speaker import EzraSpeaker
from backend.voice.listener import EzraListener
from backend.voice.conversation import EzraConversation


GOLD = "\033[38;5;178m"
RESET = "\033[0m"


def show_banner():

    print(f"""{GOLD}

    ███████ ███████ ██████   █████
    ██         ███  ██   ██ ██   ██
    █████     ███   ██████  ███████
    ██       ███    ██   ██ ██   ██
    ███████ ███████ ██   ██ ██   ██

    {TAGLINE}
    Version {VERSION}

    {RESET}""")


def show_help():

    print("""
Available commands
────────────────────────────────────────────

/help           Show available commands
/status         Show system status

/listen         Record a single voice message
/voice          Start continuous voice mode
/mute           Disable voice output
/unmute         Enable voice output

/remember TEXT  Save permanent memory
/memories       Display saved memories
/forget ID      Delete a saved memory
/clear          Clear temporary conversation

/online         Switch to Groq
/offline        Switch to Ollama

/exit           Exit Ezra
/bye            Exit Ezra

────────────────────────────────────────────
""")


def main():

    brain = EzraBrain()
    speaker = EzraSpeaker()
    listener = EzraListener()

    conversation = EzraConversation(
        brain,
        speaker,
        listener
    )

    show_banner()

    print(f"Provider: {brain.provider.upper()}")
    print(f"Saved memories: {len(brain.memory.recall())}")
    print("Type /help for available commands.\n")

    greeting = get_greeting()

    print(f"{GOLD}{NAME}:{RESET} {greeting}")
    speaker.speak(greeting)

    while True:

        try:

            question = input("\nYou: ").strip()

            if not question:
                continue

            command = question.lower()

            # Exit Ezra
            if command in ("/exit", "/bye"):

                farewell = "Goodbye, sir. Have a pleasant day."

                print(f"{GOLD}{NAME}:{RESET} {farewell}")
                speaker.speak(farewell)

                break

            # Help
            if command == "/help":

                show_help()
                continue

            # System status
            if command == "/status":

                voice_status = (
                    "Enabled" if speaker.enabled
                    else "Disabled"
                )

                print(f"""
EZRA SYSTEM STATUS
────────────────────────────────
Version:        {VERSION}
AI Provider:    {brain.provider.upper()}
Saved Memories: {len(brain.memory.recall())}
Voice Output:   {voice_status}
Input Mode:     Text
Speech Engine:  Groq Whisper
Voice Engine:   Edge TTS
────────────────────────────────
""")

                continue

            # Single voice message
            if command == "/listen":

                question = listener.listen()

                if not question:
                    continue

                print(f"You (voice): {question}")

            # Continuous voice mode
            elif command == "/voice":

                if not speaker.enabled:

                    print(
                        "Ezra: Voice output is muted. "
                        "Use /unmute first."
                    )

                    continue

                conversation.start()
                continue

            # Disable voice output
            elif command == "/mute":

                speaker.disable()

                print("Ezra: Voice output disabled.")
                continue

            # Enable voice output
            elif command == "/unmute":

                speaker.enable()

                message = "Voice output enabled, sir."

                print(f"Ezra: {message}")
                speaker.speak(message)

                continue

            # Switch to online intelligence
            elif command == "/online":

                brain.switch_provider("groq")

                print("Ezra: Groq intelligence activated.")
                continue

            # Switch to offline intelligence
            elif command == "/offline":

                brain.switch_provider("ollama")

                print("Ezra: Ollama intelligence selected.")
                continue

            # Clear temporary conversation
            elif command == "/clear":

                brain.clear_memory()

                print("Ezra: Conversation history cleared.")
                continue

            # Save permanent memory
            elif command.startswith("/remember "):

                content = question[len("/remember "):].strip()

                if content:

                    brain.memory.remember(content)

                    print("Ezra: Memory saved successfully.")

                else:

                    print("Usage: /remember TEXT")

                continue

            elif command == "/remember":

                print("Usage: /remember TEXT")
                continue

            # Display permanent memories
            elif command == "/memories":

                memories = brain.memory.recall()

                if not memories:

                    print("Ezra: No saved memories.")

                else:

                    print("\nSaved memories:")

                    for memory_id, content in memories:

                        print(f"[{memory_id}] {content}")

                continue

            # Delete permanent memory
            elif command.startswith("/forget "):

                try:

                    memory_id = int(
                        question.split(maxsplit=1)[1]
                    )

                    if brain.memory.forget(memory_id):

                        brain.clear_memory()

                        print("Ezra: Memory deleted.")

                    else:

                        print("Ezra: Memory not found.")

                except ValueError:

                    print("Usage: /forget ID")

                continue

            elif command == "/forget":

                print("Usage: /forget ID")
                continue

            # Unknown command
            elif command.startswith("/"):

                print(
                    "Ezra: Unknown command. "
                    "Type /help for assistance."
                )

                continue

            # Normal AI conversation
            response = brain.ask(question)

            print(f"\n{GOLD}{NAME}:{RESET} {response}")

            speaker.speak(response)

        except (KeyboardInterrupt, EOFError):

            print("\nEzra: Shutting down. Goodbye, sir.")
            break

        except Exception as error:

            print(f"\nEzra: System error: {error}")


if __name__ == "__main__":
    main()
