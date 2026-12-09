
import time
import secrets
import copy
from enum import Enum


class PermissionLevel(Enum):

    ALLOW = "allow"
    CONFIRM = "confirm"
    DENY = "deny"


class EzraPermissions:

    def __init__(self):

        self.confirmation_timeout = 60
        self.pending = {}

        self.policies = {

            # System information
            "system.status": PermissionLevel.ALLOW,
            "system.cpu": PermissionLevel.ALLOW,
            "system.memory": PermissionLevel.ALLOW,
            "system.storage": PermissionLevel.ALLOW,
            "system.battery": PermissionLevel.ALLOW,
            "system.temperature": PermissionLevel.ALLOW,
            "system.uptime": PermissionLevel.ALLOW,
            "system.os": PermissionLevel.ALLOW,

            # Applications
            "applications.list": PermissionLevel.ALLOW,
            "applications.open": PermissionLevel.ALLOW,

            # Media
            "media.get_volume": PermissionLevel.ALLOW,
            "media.set_volume": PermissionLevel.ALLOW,
            "media.increase_volume": PermissionLevel.ALLOW,
            "media.decrease_volume": PermissionLevel.ALLOW,
            "media.mute": PermissionLevel.ALLOW,
            "media.unmute": PermissionLevel.ALLOW,
            "media.toggle_mute": PermissionLevel.ALLOW,
            "media.playback": PermissionLevel.ALLOW,
            "media.status": PermissionLevel.ALLOW,
            "media.current_track": PermissionLevel.ALLOW,
            "media.list_players": PermissionLevel.ALLOW,
            "media.microphone_status": PermissionLevel.ALLOW,
            "media.mute_microphone": PermissionLevel.CONFIRM,
            "media.unmute_microphone": PermissionLevel.CONFIRM,

            # Files
            "files.list": PermissionLevel.CONFIRM,
            "files.search": PermissionLevel.CONFIRM,
            "files.info": PermissionLevel.CONFIRM,
            "files.create_folder": PermissionLevel.CONFIRM,
            "files.copy": PermissionLevel.CONFIRM,
            "files.move": PermissionLevel.CONFIRM,
            "files.rename": PermissionLevel.CONFIRM,
            "files.delete": PermissionLevel.DENY,

            # Power
            "power.lock": PermissionLevel.ALLOW,
            "power.suspend": PermissionLevel.CONFIRM,
            "power.hibernate": PermissionLevel.CONFIRM,
            "power.restart": PermissionLevel.CONFIRM,
            "power.shutdown": PermissionLevel.CONFIRM,
            "power.logout": PermissionLevel.CONFIRM,

            # Restricted operations
            "shell.execute": PermissionLevel.DENY,
            "system.sudo": PermissionLevel.DENY,
            "secrets.read": PermissionLevel.DENY,
        }

    def get_permission(self, action):

        return self.policies.get(
            action,
            PermissionLevel.DENY
        )

    def cleanup_expired(self):

        now = time.monotonic()

        expired = [
            token
            for token, request in self.pending.items()
            if now >= request["expires"]
        ]

        for token in expired:
            self.pending.pop(token, None)

    def request(self, action, arguments=None):

        self.cleanup_expired()

        arguments = copy.deepcopy(arguments or {})
        permission = self.get_permission(action)

        if permission == PermissionLevel.DENY:

            return {
                "allowed": False,
                "status": "denied",
                "action": action,
                "message": "Action is not permitted.",
            }

        if permission == PermissionLevel.ALLOW:

            return {
                "allowed": True,
                "status": "approved",
                "action": action,
                "arguments": arguments,
            }

        # Only one pending confirmation at a time.
        self.pending.clear()

        token = secrets.token_urlsafe(24)

        self.pending[token] = {
            "action": action,
            "arguments": arguments,
            "expires": (
                time.monotonic()
                + self.confirmation_timeout
            ),
        }

        return {
            "allowed": False,
            "status": "confirmation_required",
            "action": action,
            "arguments": copy.deepcopy(arguments),
            "token": token,
            "expires_in": self.confirmation_timeout,
        }

    def confirm(self, token):

        self.cleanup_expired()

        request = self.pending.pop(token, None)

        if request is None:

            return {
                "allowed": False,
                "status": "denied",
                "message": (
                    "Invalid or expired confirmation."
                ),
            }

        return {
            "allowed": True,
            "status": "confirmed",
            "action": request["action"],
            "arguments": request["arguments"],
        }

    def cancel(self, token):

        request = self.pending.pop(token, None)

        return {
            "allowed": False,
            "status": (
                "cancelled" if request else "not_found"
            ),
        }

    def cancel_all(self):

        self.pending.clear()

    def list_permissions(self):

        return {
            action: permission.value
            for action, permission in self.policies.items()
        }
