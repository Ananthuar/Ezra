import os
import wave
import time
import tempfile
from collections import deque
from pathlib import Path

import numpy as np
import sounddevice as sd
import webrtcvad
from groq import Groq
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


class EzraListener:

    def __init__(self):
        self.sample_rate = 16000
        self.channels = 1
        self.model = "whisper-large-v3-turbo"

        self.frame_size = 480
        self.silence_duration = 0.6
        self.wait_timeout = 10
        self.max_duration = 30

        self.noise_multiplier = 2.5
        self.minimum_volume = 150

    def listen(self):

        frames = []
        pre_buffer = deque(maxlen=10)

        speech_started = False
        consecutive_speech = 0

        vad = webrtcvad.Vad(3)

        try:

            with sd.RawInputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="int16",
                blocksize=self.frame_size
            ) as stream:

                print(
                    "Ezra: Calibrating microphone...",
                    flush=True
                )

                noise_levels = []

                for _ in range(20):
                    audio, _ = stream.read(self.frame_size)

                    samples = np.frombuffer(
                        audio, dtype=np.int16
                    ).astype(np.float32)

                    rms = np.sqrt(np.mean(samples ** 2))
                    noise_levels.append(rms)

                noise_floor = float(np.median(noise_levels))

                threshold = max(
                    self.minimum_volume,
                    noise_floor * self.noise_multiplier
                )

                print(f"Noise floor: {noise_floor:.0f}")
                print(f"Speech threshold: {threshold:.0f}")

                print("Ezra: Listening, sir...", flush=True)

                start_time = time.monotonic()

                while True:

                    audio, _ = stream.read(self.frame_size)
                    frame = bytes(audio)
                    now = time.monotonic()

                    samples = np.frombuffer(
                        frame, dtype=np.int16
                    ).astype(np.float32)

                    volume = np.sqrt(np.mean(samples ** 2))

                    is_speech = (
                        vad.is_speech(frame, self.sample_rate)
                        and volume >= threshold
                    )

                    if not speech_started:

                        pre_buffer.append(frame)

                        if is_speech:
                            consecutive_speech += 1
                        else:
                            consecutive_speech = 0

                        if consecutive_speech >= 3:

                            speech_started = True
                            speech_start = now
                            last_speech = now

                            frames.extend(pre_buffer)

                            print(
                                "Ezra: Speech detected.",
                                flush=True
                            )

                        elif now - start_time >= self.wait_timeout:
                            return ""

                    else:

                        frames.append(frame)

                        if is_speech:
                            last_speech = now

                        if now - last_speech >= self.silence_duration:
                            break

                        if now - speech_start >= self.max_duration:
                            break

            if not frames:
                return ""

            print(
                "Ezra: Processing your voice...",
                flush=True
            )

            duration = len(frames) * 0.03
            print(f"Recorded audio: {duration:.2f}s")

            processing_start = time.monotonic()

            text = self.transcribe(frames)

            elapsed = time.monotonic() - processing_start

            print(f"Transcription time: {elapsed:.2f}s")

            return text

        except Exception as error:
            print(f"Microphone error: {error}")
            return ""

    def transcribe(self, frames):

        with tempfile.TemporaryDirectory() as directory:

            filename = Path(directory) / "recording.wav"

            with wave.open(str(filename), "wb") as file:
                file.setnchannels(self.channels)
                file.setsampwidth(2)
                file.setframerate(self.sample_rate)
                file.writeframes(b"".join(frames))

            client = Groq(
                api_key=os.getenv("GROQ_API_KEY"),
                timeout=30.0
            )

            with open(filename, "rb") as audio_file:

                result = client.audio.transcriptions.create(
                    file=audio_file,
                    model=self.model,
                    response_format="json",
                    language="en",
                    temperature=0
                )

            return result.text.strip()
