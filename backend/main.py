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
from backend.voice.standby import EzraStandby


GOLD = "\033[38;2;197;161;90m"
RESET = "\033[0m"


def show_banner():

    print(GOLD)

    print(r"""
    ███████╗███████╗██████╗  █████╗
    ██╔════╝╚══███╔╝██╔══██╗██╔══██╗
    █████╗    ███╔╝ ██████╔╝███████║
    ██╔══╝   ███╔╝  ██╔══██╗██╔══██║
    ███████╗███████╗██║  ██║██║  ██║
    ╚══════╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝
    """)

    print(f"    {TAGLINE}")
    print(f"    Version {VERSION}")

    print(RESET)


def show_help():

    print("""
Available commands:

/help           Show available commands
/status         Show system status
/listen         Listen to one voice command
/voice          Start continuous voice mode
/standby        Enable hands-free wake-word mode
/mute           Disable voice output
/unmute         Enable voice output
/remember TEXT  Save information
/memories       Show saved memories
/forget ID      Delete a saved memory
/clear          Clear conversation history
/online         Use Groq intelligence
/offline        Use Ollama intelligence
/exit           Exit Ezra
/bye            Exit Ezra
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

    standby = EzraStandby(
        speaker,
        conversation
    )

    show_banner()

    print(f"Provider: {brain.provider}")
    print(f"Saved memories: {len(brain.memory.recall())}")

    greeting = get_greeting()

    print(f"\n{NAME}: {greeting}")
    speaker.speak(greeting)

    print("\nType /help for available commands.")

    while True:

        try:

            question = input("\nYou: ").strip()

            if not question:
                continue

            command = question.lower()

            if command in {"/exit", "/bye"}:

                farewell = "Goodbye, sir."

                print(f"{NAME}: {farewell}")
                speaker.speak(farewell)

                break

            elif command == "/help":

                show_help()
                continue

            elif command == "/status":

                print("\nEZRA SYSTEM STATUS")
                print("------------------")

                print(f"Version: {VERSION}")
                print(f"Provider: {brain.provider}")

                print(
                    f"Saved memories: "
                    f"{len(brain.memory.recall())}"
                )

                print(
                    f"Voice output: "
                    f"{'Enabled' if speaker.enabled else 'Disabled'}"
                )

                print("Input mode: Text")
                print("Speech recognition: Groq Whisper")
                print("Voice engine: Edge TTS")
                print("Wake-word engine: Vosk Indian English")
                print("Wake phrase: Hey Ezra")

                continue

            elif command == "/listen":

                question = listener.listen()

                if not question:
                    continue

                print(f"You: {question}")

            elif command == "/voice":

                if not speaker.enabled:

                    print(
                        "Enable voice output using /unmute."
                    )

                    continue

                conversation.start()
                continue

            elif command == "/standby":

                if not speaker.enabled:

                    print(
                        "Enable voice output using /unmute."
                    )

                    continue

                standby.start()
                continue

            elif command == "/mute":

                speaker.disable()
                print("Voice output disabled.")

                continue

            elif command == "/unmute":

                speaker.enable()
                print("Voice output enabled.")

                speaker.speak(
                    "Voice output enabled, sir."
                )

                continue

            elif command == "/online":

                brain.switch_provider("groq")
                print("Switched to online intelligence.")

                continue

            elif command == "/offline":

                brain.switch_provider("ollama")
                print("Switched to offline intelligence.")

                continue

            elif command == "/clear":

                brain.clear_memory()
                print("Conversation history cleared.")

                continue

            elif command.startswith("/remember "):

                content = question[len("/remember "):].strip()

                if content:

                    brain.memory.remember(content)
                    print("Memory saved.")

                continue

            elif command == "/memories":

                memories = brain.memory.recall()

                if not memories:

                    print("No saved memories.")

                else:

                    for memory_id, content in memories:

                        print(f"{memory_id}. {content}")

                continue

            elif command.startswith("/forget "):

                try:

                    memory_id = int(
                        question.split(maxsplit=1)[1]
                    )

                    if brain.memory.forget(memory_id):

                        brain.clear_memory()
                        print("Memory deleted.")

                    else:

                        print("Memory not found.")

                except ValueError:

                    print("Usage: /forget ID")

                continue

            elif command.startswith("/"):

                print("Unknown command. Type /help.")

                continue

            response = brain.ask(question)

            print(f"{NAME}: {response}")

            speaker.speak(response)

        except (KeyboardInterrupt, EOFError):

            print("\nEzra: Goodbye, sir.")
            break

        except Exception as error:

            print(f"Error: {error}")


if __name__ == "__main__":

    main()

