
from backend.tools.system import EzraSystem
from backend.tools.applications import EzraApplications
from backend.tools.media import EzraMedia
from backend.tools.files import EzraFiles
from backend.tools.power import EzraPower

from backend.security.permissions import EzraPermissions
from backend.security.audit import EzraAudit


class EzraToolRegistry:

    def __init__(self):

        self.system = EzraSystem()
        self.applications = EzraApplications()
        self.media = EzraMedia()
        self.files = EzraFiles()
        self.power = EzraPower()

        self.permissions = EzraPermissions()
        self.audit = EzraAudit()

        # Disruptive power actions remain simulated.
        self.power_dry_run = True

        self.tools = {}

        self.register_tools()

    def register(
        self,
        name,
        function,
        description,
        required=None,
        optional=None,
    ):

        self.tools[name] = {
            "function": function,
            "description": description,
            "required": required or {},
            "optional": optional or {},
        }

    def register_tools(self):

        # SYSTEM INFORMATION

        self.register(
            "system.status",
            self.system.get_system_status,
            "Get complete system status."
        )

        self.register(
            "system.cpu",
            self.system.get_cpu,
            "Get CPU usage and core count."
        )

        self.register(
            "system.memory",
            self.system.get_memory,
            "Get RAM usage."
        )

        self.register(
            "system.storage",
            self.system.get_storage,
            "Get storage information."
        )

        self.register(
            "system.battery",
            self.system.get_battery,
            "Get battery information."
        )

        self.register(
            "system.temperature",
            self.system.get_temperature,
            "Get hardware temperatures."
        )

        self.register(
            "system.uptime",
            self.system.get_uptime,
            "Get system uptime."
        )

        self.register(
            "system.os",
            self.system.get_os,
            "Get operating system information."
        )

        # APPLICATIONS

        self.register(
            "applications.list",
            self.applications.list_applications,
            "List supported applications."
        )

        self.register(
            "applications.open",
            self.applications.open_application,
            "Launch an approved application.",
            required={"name": str}
        )

        # MEDIA

        self.register(
            "media.get_volume",
            self.media.get_volume,
            "Get current speaker volume."
        )

        self.register(
            "media.set_volume",
            self.media.set_volume,
            "Set volume between 0 and 100.",
            required={"percentage": int}
        )

        self.register(
            "media.increase_volume",
            self.media.increase_volume,
            "Increase speaker volume.",
            optional={"amount": int}
        )

        self.register(
            "media.decrease_volume",
            self.media.decrease_volume,
            "Decrease speaker volume.",
            optional={"amount": int}
        )

        self.register(
            "media.mute",
            self.media.mute,
            "Mute speakers."
        )

        self.register(
            "media.unmute",
            self.media.unmute,
            "Unmute speakers."
        )

        self.register(
            "media.toggle_mute",
            self.media.toggle_mute,
            "Toggle speaker mute."
        )

        self.register(
            "media.playback",
            self.media.media_action,
            "Control media playback.",
            required={"action": str}
        )

        self.register(
            "media.status",
            self.media.get_playback_status,
            "Get playback status."
        )

        self.register(
            "media.current_track",
            self.media.get_current_track,
            "Identify current media track."
        )

        self.register(
            "media.list_players",
            self.media.list_players,
            "List active media players."
        )

        self.register(
            "media.microphone_status",
            self.media.get_microphone_status,
            "Get microphone mute status."
        )

        self.register(
            "media.mute_microphone",
            self.media.mute_microphone,
            "Mute microphone."
        )

        self.register(
            "media.unmute_microphone",
            self.media.unmute_microphone,
            "Unmute microphone."
        )

        # FILE MANAGEMENT

        self.register(
            "files.list",
            self.files.list_directory,
            "List files in an approved directory.",
            required={"path": str}
        )

        self.register(
            "files.search",
            self.files.search_files,
            "Search filenames.",
            required={"query": str},
            optional={"directory": str}
        )

        self.register(
            "files.info",
            self.files.get_file_info,
            "Get file metadata.",
            required={"path": str}
        )

        self.register(
            "files.create_folder",
            self.files.create_folder,
            "Create a folder.",
            required={"path": str}
        )

        self.register(
            "files.copy",
            self.files.copy_file,
            "Copy a file without overwriting.",
            required={
                "source": str,
                "destination": str,
            }
        )

        self.register(
            "files.move",
            self.files.move_file,
            "Move a file without overwriting.",
            required={
                "source": str,
                "destination": str,
            }
        )

        self.register(
            "files.rename",
            self.files.rename_file,
            "Rename a file.",
            required={
                "path": str,
                "new_name": str,
            }
        )

        # POWER MANAGEMENT

        for action in (
            "lock",
            "suspend",
            "hibernate",
            "restart",
            "shutdown",
            "logout",
        ):

            self.register(
                f"power.{action}",
                lambda action=action: self.power.execute(
                    action,
                    confirmed=True,
                    dry_run=(
                        False if action == "lock"
                        else self.power_dry_run
                    ),
                ),
                f"Request system {action}."
            )

    def list_tools(self):

        return {
            name: {
                "description": tool["description"],
                "permission": (
                    self.permissions
                    .get_permission(name).value
                ),
                "required": {
                    key: value.__name__
                    for key, value
                    in tool["required"].items()
                },
                "optional": {
                    key: value.__name__
                    for key, value
                    in tool["optional"].items()
                },
            }
            for name, tool in self.tools.items()
        }

    def validate_arguments(self, name, arguments):

        if not isinstance(arguments, dict):
            return "Arguments must be a dictionary."

        tool = self.tools[name]

        required = tool["required"]
        optional = tool["optional"]

        allowed = {**required, **optional}

        for key in arguments:

            if key not in allowed:
                return f"Unexpected argument: {key}"

        for key in required:

            if key not in arguments:
                return f"Missing argument: {key}"

        for key, value in arguments.items():

            if type(value) is not allowed[key]:
                return f"Invalid type for argument: {key}"

            if isinstance(value, str):

                if not value.strip():
                    return f"Empty argument: {key}"

                if len(value) > 4096:
                    return f"Argument too long: {key}"

        return None

    def request(self, name, arguments=None):

        if arguments is None:
            arguments = {}

        if name not in self.tools:

            self.audit.log(
                "unknown_tool",
                "denied"
            )

            return {
                "success": False,
                "status": "denied",
                "message": "Unknown or restricted tool.",
            }

        error = self.validate_arguments(
            name,
            arguments
        )

        if error:

            self.audit.log(name, "invalid_arguments")

            return {
                "success": False,
                "status": "invalid_arguments",
                "message": error,
            }

        decision = self.permissions.request(
            name,
            arguments
        )

        self.audit.log(
            name,
            decision["status"]
        )

        if not decision["allowed"]:
            return {
                "success": False,
                **decision,
            }

        return self._execute(
            decision["action"],
            decision["arguments"]
        )

    def confirm(self, token):

        decision = self.permissions.confirm(token)

        if not decision["allowed"]:
            return {
                "success": False,
                **decision,
            }

        self.audit.log(
            decision["action"],
            "confirmed"
        )

        return self._execute(
            decision["action"],
            decision["arguments"]
        )

    def cancel(self, token):

        result = self.permissions.cancel(token)

        self.audit.log(
            "confirmation",
            result["status"]
        )

        return result

    def _execute(self, name, arguments):

        try:

            result = self.tools[name]["function"](
                **arguments
            )

            success = (
                result.get("success", True)
                if isinstance(result, dict)
                else True
            )

            self.audit.log(
                name,
                "success" if success else "failed"
            )

            return {
                "success": success,
                "tool": name,
                "result": result,
            }

        except Exception:

            self.audit.log(name, "error")

            return {
                "success": False,
                "tool": name,
                "message": "Tool execution failed.",
            }
