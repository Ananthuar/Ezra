import json
from pathlib import Path

import sounddevice as sd
from vosk import Model, KaldiRecognizer, SetLogLevel


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    ROOT / "models" / "vosk-model-small-en-in-0.4"
)


class EzraWakeWord:

    def __init__(self):
        self.sample_rate = 16000
        self.frame_size = 1600
        self.model = None
        self.min_confidence = 0.80

        self.wake_phrases = {
            "hey ezra"
        }

        self.grammar = json.dumps([
            "hey ezra",
            "[unk]"
        ])

        SetLogLevel(-1)

    def wait(self):

        try:

            if not MODEL_PATH.is_dir():
                print(f"Model not found: {MODEL_PATH}")
                return False

            if self.model is None:
                print("Ezra: Loading wake-word engine...")
                self.model = Model(str(MODEL_PATH))

            recognizer = KaldiRecognizer(
                self.model,
                self.sample_rate,
                self.grammar
            )

            recognizer.SetWords(True)

            print("\nEzra: Standby mode activated.")
            print('Say "Hey Ezra" to activate.')

            with sd.RawInputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16",
                blocksize=self.frame_size
            ) as stream:

                while True:

                    audio, _ = stream.read(self.frame_size)

                    if recognizer.AcceptWaveform(bytes(audio)):

                        result = json.loads(
                            recognizer.Result()
                        )

                        text = result.get(
                            "text", ""
                        ).lower().strip()

                        if not text:
                            continue

                        words = result.get("result", [])

                        confidence = min(
                            (
                                word.get("conf", 0)
                                for word in words
                            ),
                            default=0
                        )

                        print(
                            f"Heard: {text} | "
                            f"Confidence: {confidence:.2f}",
                            flush=True
                        )

                        if (
                            text in self.wake_phrases
                            and confidence >= self.min_confidence
                        ):

                            print("Ezra: Wake word detected.")

                            return True

        except KeyboardInterrupt:

            print("\nEzra: Standby mode stopped.")
            return False

        except Exception as error:

            print(f"Wake word error: {error}")
            return False
