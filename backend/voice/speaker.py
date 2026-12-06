import asyncio
import subprocess
import tempfile
from pathlib import Path

import edge_tts


class EzraSpeaker:

    def __init__(self):
        self.voice = "en-GB-RyanNeural"
        self.rate = "-8%"
        self.pitch = "-5Hz"
        self.enabled = True

    async def generate_audio(self, text, filename):
        communicate = edge_tts.Communicate(
            text=text,
            voice=self.voice,
            rate=self.rate,
            pitch=self.pitch
        )

        await communicate.save(str(filename))

    def speak(self, text):
        if not self.enabled or not text.strip():
            return

        try:
            with tempfile.TemporaryDirectory() as directory:
                filename = Path(directory) / "speech.mp3"

                asyncio.run(
                    self.generate_audio(text, filename)
                )

                subprocess.run(
                    [
                        "mpv",
                        "--no-video",
                        "--really-quiet",
                        str(filename)
                    ],
                    check=True
                )

        except Exception as error:
            print(f"Voice error: {error}")

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False
