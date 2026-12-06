import time


class EzraConversation:

    def __init__(self, brain, speaker, listener):

        self.brain = brain
        self.speaker = speaker
        self.listener = listener

        self.stop_commands = {
            "stop listening",
            "ezra stop listening",
            "stop voice mode",
            "exit voice mode",
            "return to text mode",
            "goodbye ezra",
            "go to sleep",
            "standby",
            "go to standby"
        }

    def start(self, from_standby=False):

        if from_standby:

            print("\nEzra: Yes, sir?")
            self.speaker.speak("Yes, sir?")

        else:

            print("\nEzra: Voice mode activated.")

            self.speaker.speak(
                "Voice mode activated. I am listening, sir."
            )

        try:

            while True:

                question = self.listener.listen()

                if not question:

                    time.sleep(0.5)
                    continue

                print(f"You: {question}")

                command = question.lower().strip(" .!?,")
                command = command.replace(",", "")

                if command in self.stop_commands:

                    if from_standby:

                        print("Ezra: Returning to standby.")

                        self.speaker.speak(
                            "Returning to standby, sir."
                        )

                    else:

                        print("Ezra: Returning to text mode.")

                        self.speaker.speak(
                            "Returning to text mode, sir."
                        )

                    return

                try:

                    response = self.brain.ask(question)

                    print(f"Ezra: {response}")

                    self.speaker.speak(response)

                except Exception as error:

                    print(f"Response error: {error}")

                    self.speaker.speak(
                        "I encountered an error, sir."
                    )

        except KeyboardInterrupt:

            if from_standby:
                raise

            print("\nEzra: Voice mode stopped.")
