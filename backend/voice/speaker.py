 
import asyncio
import time

import edge_tts

from backend.voice.formatter import EzraSpeechFormatter


class EzraSpeaker:

    def __init__(self):

        self.voice = "en-GB-RyanNeural"
        self.rate = "-8%"
        self.pitch = "-5Hz"

        self.enabled = True
        self.formatter = EzraSpeechFormatter()

        self.last_spoken_text = ""

    async def stream_audio(self, text):

        process = None
        start_time = time.monotonic()
        first_chunk = True

        try:

            communicate = edge_tts.Communicate(
                text=text,
                voice=self.voice,
                rate=self.rate,
                pitch=self.pitch,
            )

            process = await asyncio.create_subprocess_exec(
                "mpv",
                "--no-video",
                "--really-quiet",
                "--no-cache",
                "--demuxer=lavf",
                "--demuxer-lavf-format=mp3",
                "-",
                stdin=asyncio.subprocess.PIPE,
            )

            async for chunk in communicate.stream():

                if chunk["type"] == "audio":

                    if first_chunk:

                        elapsed = (
                            time.monotonic() - start_time
                        )

                        print(
                            f"First audio chunk: "
                            f"{elapsed:.2f}s",
                            flush=True,
                        )

                        first_chunk = False

                    process.stdin.write(chunk["data"])

                    await process.stdin.drain()

            process.stdin.close()

            await process.stdin.wait_closed()

            return_code = await process.wait()

            if return_code != 0:

                raise RuntimeError(
                    f"MPV exited with code {return_code}"
                )

        finally:

            if process is not None:

                if process.returncode is None:

                    try:
                        process.terminate()
                    except ProcessLookupError:
                        pass

                    try:

                        await asyncio.wait_for(
                            process.wait(),
                            timeout=3,
                        )

                    except asyncio.TimeoutError:

                        process.kill()
                        await process.wait()

    def speak(
        self,
        text,
        provider="groq",
        intelligent=True,
    ):

        if not self.enabled or not text.strip():
            return

        try:

            start_time = time.monotonic()

            speech = self.formatter.format(
                text,
                provider=provider,
                intelligent=intelligent,
            )

            self.last_spoken_text = speech

            if not speech:
                return

            if speech != text.strip():

                elapsed = (
                    time.monotonic() - start_time
                )

                print(
                    f"Speech formatting: "
                    f"{elapsed:.2f}s",
                    flush=True,
                )

            asyncio.run(
                asyncio.wait_for(
                    self.stream_audio(speech),
                    timeout=300,
                )
            )

        except Exception as error:

            print(f"Voice error: {error}")

    def enable(self):

        self.enabled = True

    def disable(self):

        self.enabled = False

