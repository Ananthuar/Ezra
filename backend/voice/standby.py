from backend.voice.wakeword import EzraWakeWord


class EzraStandby:

    def __init__(self, speaker, conversation):
        self.speaker = speaker
        self.conversation = conversation
        self.wakeword = EzraWakeWord()

    def start(self):

        print("\nEzra: Hands-free mode enabled.")
        print("Press Ctrl+C to return to text mode.")

        try:

            while True:

                activated = self.wakeword.wait()

                if not activated:
                    break

                self.conversation.start(
                    from_standby=True
                )

        except KeyboardInterrupt:

            pass

        finally:

            print("\nEzra: Returning to text mode.")


