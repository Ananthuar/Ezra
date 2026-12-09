
import json
import os
from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[2]


class EzraAudit:

    def __init__(self):

        self.log_path = ROOT / "data" / "audit.log"

        self.log_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def log(self, action, status):

        entry = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "action": action,
            "status": status,
        }

        flags = (
            os.O_WRONLY
            | os.O_CREAT
            | os.O_APPEND
            | os.O_NOFOLLOW
        )

        descriptor = os.open(
            self.log_path,
            flags,
            0o600,
        )

        with os.fdopen(
            descriptor,
            "a",
            encoding="utf-8",
        ) as file:

            os.fchmod(file.fileno(), 0o600)

            file.write(
                json.dumps(entry) + "\n"
            )

        return entry

    def recent(self, limit=20):

        if not self.log_path.exists():
            return []

        limit = max(1, min(int(limit), 100))

        with self.log_path.open(
            "r",
            encoding="utf-8",
        ) as file:

            lines = file.readlines()[-limit:]

        entries = []

        for line in lines:

            try:
                entries.append(json.loads(line))

            except json.JSONDecodeError:
                continue

        return entries
