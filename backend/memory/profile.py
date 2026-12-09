
import json
import os
import re
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROFILE_PATH = ROOT / "data" / "profile.json"


class EzraProfile:

    def __init__(self):

        self.path = PROFILE_PATH

        self.data = {
            "name": "",
            "preferred_address": "",
        }

        self.load()

    def load(self):

        if not self.path.exists():
            return

        with self.path.open(
            "r", encoding="utf-8"
        ) as file:

            saved = json.load(file)

        for key in self.data:

            value = saved.get(key)

            if isinstance(value, str):
                self.data[key] = self.validate(value)

    def save(self):

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        descriptor, temporary = tempfile.mkstemp(
            dir=self.path.parent,
            prefix=".profile-",
        )

        try:

            with os.fdopen(
                descriptor,
                "w",
                encoding="utf-8",
            ) as file:

                json.dump(
                    self.data,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

            os.replace(temporary, self.path)

        finally:

            if os.path.exists(temporary):
                os.unlink(temporary)

    @staticmethod
    def validate(value):

        value = " ".join(value.strip().split())

        if len(value) > 60:
            raise ValueError("Name or title is too long.")

        if not all(
            character.isalpha()
            or character in " .'-"
            for character in value
        ):
            raise ValueError(
                "Please use a valid name or title."
            )

        return value

    @property
    def name(self):
        return self.data["name"]

    @property
    def address(self):
        return self.data["preferred_address"]

    def set_name(self, name):

        name = self.validate(name)

        if not name:
            raise ValueError("Name cannot be empty.")

        self.data["name"] = name
        self.data["preferred_address"] = name

        self.save()

    def set_address(self, address):

        self.data["preferred_address"] = (
            self.validate(address)
        )

        self.save()

    def personalize(self, text):

        # Adapt legacy responses containing "sir".

        if self.address:

            return re.sub(
                r"\bsir\b",
                lambda match: self.address,
                text,
                flags=re.IGNORECASE,
            )

        text = re.sub(
            r",\s*sir\b",
            "",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"\bsir\b[,.]?",
            "",
            text,
            flags=re.IGNORECASE,
        )

        return text.strip()

    def handle_request(self, question):

        text = question.strip().rstrip(".!?")
        command = text.casefold()

        if command in {
            "what is my name",
            "what's my name",
            "do you know my name",
        }:

            if self.name:
                return f"Your name is {self.name}."

            return "You haven't told me your name yet."

        if command in {
            "what do you call me",
            "how do you address me",
        }:

            if self.address:

                return (
                    f"Your preferred form of address "
                    f"is {self.address}."
                )

            return (
                "You prefer no personal title."
            )

        if command in {
            "don't use my name",
            "do not use my name",
            "don't call me anything",
            "stop using my name",
            "no title",
        }:

            self.set_address("")

            return (
                "Understood. I will no longer "
                "use a personal title."
            )

        match = re.fullmatch(
            r"(?:my name is|remember my name is|"
            r"change my name to|set my name to)"
            r"\s+(.+)",
            text,
            flags=re.IGNORECASE,
        )

        if match:

            self.set_name(match.group(1))

            return (
                f"Nice to meet you, {self.name}. "
                "I will remember your name."
            )

        match = re.fullmatch(
            r"(?:(?:please )?call me|"
            r"address me as|refer to me as)"
            r"\s+(.+)",
            text,
            flags=re.IGNORECASE,
        )

        if match:

            address = match.group(1)

            if address.casefold() in {
                "my name",
                "by my name",
            }:

                if not self.name:

                    return (
                        "Please tell me your name first."
                    )

                address = self.name

            if address.casefold() == "sir":
                address = "Sir"

            elif address.casefold() == "madam":
                address = "Madam"

            self.set_address(address)

            return (
                f"Of course, {self.address}. "
                "I have saved your preference."
            )

        return None
