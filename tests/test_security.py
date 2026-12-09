
import unittest

from backend.security.permissions import EzraPermissions
from backend.security.audit import EzraAudit


class TestEzraSecurity(unittest.TestCase):

    def setUp(self):

        self.permissions = EzraPermissions()

    def test_allowed_action(self):

        result = self.permissions.request(
            "system.battery"
        )

        self.assertTrue(result["allowed"])

    def test_denied_action(self):

        result = self.permissions.request(
            "shell.execute"
        )

        self.assertFalse(result["allowed"])
        self.assertEqual(result["status"], "denied")

    def test_unknown_action(self):

        result = self.permissions.request(
            "unknown.action"
        )

        self.assertFalse(result["allowed"])

    def test_confirmation_required(self):

        result = self.permissions.request(
            "power.shutdown"
        )

        self.assertFalse(result["allowed"])

        self.assertEqual(
            result["status"],
            "confirmation_required",
        )

    def test_confirmation(self):

        request = self.permissions.request(
            "power.shutdown"
        )

        result = self.permissions.confirm(
            request["token"]
        )

        self.assertTrue(result["allowed"])

    def test_token_reuse(self):

        request = self.permissions.request(
            "power.restart"
        )

        token = request["token"]

        self.permissions.confirm(token)

        result = self.permissions.confirm(token)

        self.assertFalse(result["allowed"])

    def test_cancellation(self):

        request = self.permissions.request(
            "power.shutdown"
        )

        token = request["token"]

        self.permissions.cancel(token)

        result = self.permissions.confirm(token)

        self.assertFalse(result["allowed"])

    def test_expiration(self):

        self.permissions.confirmation_timeout = 0

        request = self.permissions.request(
            "power.shutdown"
        )

        result = self.permissions.confirm(
            request["token"]
        )

        self.assertFalse(result["allowed"])

    def test_argument_integrity(self):

        arguments = {
            "source": "sample.txt",
            "destination": "copy.txt",
        }

        request = self.permissions.request(
            "files.copy",
            arguments,
        )

        arguments["destination"] = "changed.txt"

        result = self.permissions.confirm(
            request["token"]
        )

        self.assertEqual(
            result["arguments"]["destination"],
            "copy.txt",
        )

    def test_new_request_invalidates_old(self):

        first = self.permissions.request(
            "power.shutdown"
        )

        self.permissions.request(
            "power.restart"
        )

        result = self.permissions.confirm(
            first["token"]
        )

        self.assertFalse(result["allowed"])

    def test_audit_logging(self):

        audit = EzraAudit()

        audit.log(
            "security.test",
            "success",
        )

        entries = audit.recent(1)

        self.assertEqual(
            entries[-1]["action"],
            "security.test",
        )


if __name__ == "__main__":
    unittest.main()
