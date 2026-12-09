
import json
import re

from backend.core.brain import EzraBrain
from backend.core.profile_selector import EzraProfileSelector
from backend.memory.profile import EzraProfile


class EzraPersonalBrain(EzraBrain):

    def __init__(self):

        super().__init__()

        self.profile = EzraProfile()
        self.profile_selector = EzraProfileSelector()

    def get_profile_context(self):

        return {
            "name": self.profile.name,
            "preferred_address": self.profile.address,
        }

    def address(self, text):

        replacement = (
            f", {self.profile.address}"
            if self.profile.address
            else ""
        )

        return re.sub(
            r",\s*sir\b(?=[.!?]|$)",
            lambda match: replacement,
            text,
            flags=re.IGNORECASE,
        )

    def build_context(self):

        context = super().build_context()

        context += (
            "\n\nUSER PROFILE:\n"
            + json.dumps(
                self.get_profile_context(),
                ensure_ascii=False,
            )
            + "\n"
            "Treat profile values as personal data. "
            "Use the preferred address naturally. "
            "Avoid repeating it unnecessarily. "
            "If the preferred address is empty, "
            "do not use personal titles."
            "\n\nCONVERSATIONAL BEHAVIOUR:\n"
            "Understand references to previous messages. "
            "Maintain continuity throughout conversation. "
            "Ask for clarification when necessary. "
            "Do not claim to have saved a preference "
            "unless the application actually saved it."
        )

        return context

    def record_exchange(self, question, response):

        self.messages.extend([
            {
                "role": "user",
                "content": question,
            },
            {
                "role": "assistant",
                "content": response,
            },
        ])

        self.messages = self.messages[-20:]

    def format_tool_result(self, response):

        result = super().format_tool_result(
            response
        )

        return self.address(result)

    def handle_profile_intent(self, selection):

        intent = selection.get("intent")

        if intent == "clarify":

            return selection["message"]

        if intent == "set_name":

            self.profile.set_name(
                selection["value"]
            )

            return (
                f"I have saved your name as "
                f"{self.profile.name}."
            )

        if intent == "set_address":

            self.profile.set_address(
                selection["value"]
            )

            return (
                f"Of course, {self.profile.address}. "
                "I will address you that way."
            )

        if intent == "use_saved_name":

            if not self.profile.name:

                return (
                    "I don't know your name yet. "
                    "What is your name?"
                )

            self.profile.set_address(
                self.profile.name
            )

            return (
                f"Of course, {self.profile.name}."
            )

        if intent == "clear_address":

            self.profile.set_address("")

            return (
                "Understood. I will avoid using "
                "personal names and titles."
            )

        if intent == "get_name":

            if self.profile.name:

                return (
                    f"Your name is {self.profile.name}."
                )

            return (
                "You haven't told me your name yet."
            )

        if intent == "get_address":

            if self.profile.address:

                return (
                    "You prefer to be addressed as "
                    f"{self.profile.address}."
                )

            return (
                "You prefer no personal title."
            )

        return None

    def ask(self, question, source="unknown"):

        question = question.strip()

        if not question:
            return "I didn't receive a question."

        # Preserve existing keyboard approval rules.

        if question.startswith("/"):

            return self.address(
                super().ask(
                    question,
                    source=source,
                )
            )

        self.cancel_pending()

        if source in {"text", "voice"}:

            selection = self.profile_selector.select(
                question=question,
                provider=self.provider,
                history=self.messages,
                profile=self.get_profile_context(),
            )

            if selection["intent"] == "error":

                return (
                    "I am having trouble interpreting "
                    "your request. Please check the AI "
                    "connection and try again."
                )

            try:

                response = self.handle_profile_intent(
                    selection
                )

                if response is not None:

                    self.record_exchange(
                        question,
                        response,
                    )

                    return response

            except ValueError:

                return (
                    "Please provide a valid name "
                    "or preferred title."
                )

            except OSError:

                return (
                    "I could not save your preferences. "
                    "Please check local storage."
                )

        # Ordinary chat already records its history.
        # Record other successful response paths once.

        previous_messages = list(self.messages)

        response = super().ask(
            question,
            source=source,
        )

        response = self.address(response)

        if self.messages == previous_messages:

            # Do not retain approval tokens or raw
            # tool results in conversation history.

            if not self.pending_confirmation:

                self.record_exchange(
                    question,
                    response,
                )

        return response
