
import re
import shutil
import subprocess


class EzraMedia:

    def __init__(self):
        self.sink = "@DEFAULT_AUDIO_SINK@"
        self.source = "@DEFAULT_AUDIO_SOURCE@"
        self.volume_step = 10
        self.max_volume = 100

    @staticmethod
    def run_command(command):

        if not shutil.which(command[0]):
            return {
                "success": False,
                "message": f"{command[0]} is not installed."
            }

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=5,
                check=True,
            )

            return {
                "success": True,
                "output": result.stdout.strip(),
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": "Command timed out."
            }

        except subprocess.CalledProcessError as error:
            return {
                "success": False,
                "message": (
                    error.stderr.strip()
                    or "Command failed."
                )
            }

        except OSError as error:
            return {
                "success": False,
                "message": str(error)
            }

    def get_volume(self):

        result = self.run_command(
            ["wpctl", "get-volume", self.sink]
        )

        if not result["success"]:
            return result

        output = result["output"]

        match = re.search(
            r"Volume:\s*([\d.]+)", output
        )

        if not match:
            return {
                "success": False,
                "message": "Unable to read volume."
            }

        return {
            "success": True,
            "volume_percent": round(
                float(match.group(1)) * 100
            ),
            "muted": "[MUTED]" in output,
        }

    def set_volume(self, percentage):

        if (
            isinstance(percentage, bool)
            or not isinstance(percentage, int)
            or not 0 <= percentage <= self.max_volume
        ):
            return {
                "success": False,
                "message": "Volume must be an integer from 0 to 100."
            }

        result = self.run_command([
            "wpctl",
            "set-volume",
            self.sink,
            f"{percentage}%"
        ])

        if not result["success"]:
            return result

        return self.get_volume()

    def increase_volume(self, amount=10):

        if (
            isinstance(amount, bool)
            or not isinstance(amount, int)
            or not 1 <= amount <= 100
        ):
            return {
                "success": False,
                "message": "Invalid volume adjustment."
            }

        current = self.get_volume()

        if not current["success"]:
            return current

        target = min(
            self.max_volume,
            current["volume_percent"] + amount
        )

        return self.set_volume(target)

    def decrease_volume(self, amount=10):

        if (
            isinstance(amount, bool)
            or not isinstance(amount, int)
            or not 1 <= amount <= 100
        ):
            return {
                "success": False,
                "message": "Invalid volume adjustment."
            }

        current = self.get_volume()

        if not current["success"]:
            return current

        target = max(
            0,
            min(
                self.max_volume,
                current["volume_percent"] - amount
            )
        )

        return self.set_volume(target)

    def mute(self):

        result = self.run_command([
            "wpctl", "set-mute", self.sink, "1"
        ])

        if not result["success"]:
            return result

        return self.get_volume()

    def unmute(self):

        result = self.run_command([
            "wpctl", "set-mute", self.sink, "0"
        ])

        if not result["success"]:
            return result

        return self.get_volume()

    def toggle_mute(self):

        result = self.run_command([
            "wpctl", "set-mute", self.sink, "toggle"
        ])

        if not result["success"]:
            return result

        return self.get_volume()

    def get_microphone_status(self):

        result = self.run_command([
            "wpctl", "get-volume", self.source
        ])

        if not result["success"]:
            return result

        return {
            "success": True,
            "muted": "[MUTED]" in result["output"],
        }

    def mute_microphone(self):

        result = self.run_command([
            "wpctl", "set-mute", self.source, "1"
        ])

        if not result["success"]:
            return result

        return self.get_microphone_status()

    def unmute_microphone(self):

        result = self.run_command([
            "wpctl", "set-mute", self.source, "0"
        ])

        if not result["success"]:
            return result

        return self.get_microphone_status()

    def list_players(self):

        result = self.run_command([
            "playerctl", "--list-all"
        ])

        if not result["success"]:
            return result

        return {
            "success": True,
            "players": result["output"].splitlines(),
        }

    def media_action(self, action):

        allowed_actions = {
            "play",
            "pause",
            "play-pause",
            "next",
            "previous",
            "stop",
        }

        if action not in allowed_actions:
            return {
                "success": False,
                "message": "Unsupported media action."
            }

        result = self.run_command([
            "playerctl", action
        ])

        if not result["success"]:
            return result

        return {
            "success": True,
            "action": action,
            "message": f"Media command completed: {action}."
        }

    def get_playback_status(self):

        return self.run_command([
            "playerctl", "status"
        ])

    def get_current_track(self):

        result = self.run_command([
            "playerctl",
            "metadata",
            "--format",
            "{{artist}} - {{title}}"
        ])

        if not result["success"]:
            return result

        return {
            "success": True,
            "track": result["output"],
        }
