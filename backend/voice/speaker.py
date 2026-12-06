import asyncio
import time

import edge_tts


class EzraSpeaker:

    def __init__(self):
        self.voice = "en-GB-RyanNeural"
        self.rate = "-8%"
        self.pitch = "-5Hz"
        self.enabled = True

    async def stream_audio(self, text):

        process = None
        start_time = time.monotonic()
        first_chunk = True

        try:

            communicate = edge_tts.Communicate(
                text=text,
                voice=self.voice,
                rate=self.rate,
                pitch=self.pitch
            )

            process = await asyncio.create_subprocess_exec(
                "mpv",
                "--no-video",
                "--really-quiet",
                "--no-cache",
                "--demuxer=lavf",
                "--demuxer-lavf-format=mp3",
                "-",
                stdin=asyncio.subprocess.PIPE
            )

            async for chunk in communicate.stream():

                if chunk["type"] == "audio":

                    if first_chunk:

                        elapsed = (
                            time.monotonic() - start_time
                        )

                        print(
                            f"First audio chunk: {elapsed:.2f}s",
                            flush=True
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

                    process.terminate()

                    await process.wait()

    def speak(self, text):

        if not self.enabled or not text.strip():
            return

        try:

            asyncio.run(self.stream_audio(text))

        except Exception as error:

            print(f"Voice error: {error}")

    def enable(self):
        self.enabled = True

    def disable(self):
        self.enabled = False
