
import shutil
import subprocess


class EzraPower:

    def __init__(self):

        self.actions = {
            "lock": ["loginctl", "lock-session"],
            "suspend": ["systemctl", "suspend"],
            "hibernate": ["systemctl", "hibernate"],
            "restart": ["systemctl", "reboot"],
            "shutdown": ["systemctl", "poweroff"],
            "logout": ["loginctl", "terminate-session", "self"],
        }

        self.aliases = {
            "sleep": "suspend",
            "reboot": "restart",
            "power off": "shutdown",
            "shut down": "shutdown",
            "lock screen": "lock",
            "log out": "logout",
            "sign out": "logout",
        }

        self.confirmation_required = {
            "suspend",
            "hibernate",
            "restart",
            "shutdown",
            "logout",
        }

    def normalize_action(self, action):

        action = " ".join(action.lower().split())

        return self.aliases.get(action, action)

    def list_actions(self):

        return {
            action: {
                "available": shutil.which(command[0]) is not None,
                "confirmation_required": (
                    action in self.confirmation_required
                ),
            }
            for action, command in self.actions.items()
        }

    def execute(
        self,
        action,
        confirmed=False,
        dry_run=True,
    ):

        action = self.normalize_action(action)

        if action not in self.actions:
            return {
                "success": False,
                "message": "Unsupported power action.",
            }

        command = self.actions[action]

        executable = shutil.which(command[0])

        if executable is None:
            return {
                "success": False,
                "message": f"{command[0]} is unavailable.",
            }

        if (
            action in self.confirmation_required
            and confirmed is not True
        ):
            return {
                "success": False,
                "confirmation_required": True,
                "action": action,
                "message": (
                    f"Confirmation required before {action}."
                ),
            }

        if dry_run:
            return {
                "success": True,
                "dry_run": True,
                "action": action,
                "command": command,
                "message": (
                    f"Simulation successful. "
                    f"No power action was executed."
                ),
            }

        try:

            subprocess.run(
                [executable, *command[1:]],
                capture_output=True,
                text=True,
                timeout=15,
                check=True,
            )

            return {
                "success": True,
                "action": action,
                "message": f"Power action requested: {action}.",
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "message": (
                    "Power command timed out. "
                    "Actual system state is unknown."
                ),
            }

        except subprocess.CalledProcessError as error:
            return {
                "success": False,
                "message": (
                    error.stderr.strip()
                    or "Power action failed."
                ),
            }

        except OSError as error:
            return {
                "success": False,
                "message": str(error),
            }

