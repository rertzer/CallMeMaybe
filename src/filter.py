import math
from pydantic import BaseModel
from .logits import Logits
from .numbermachine import NumberMachine


class Filter(BaseModel):
    patterns: list[str]
    logits: Logits | None = None

    def filter(self: "Filter", chunk: str, logits: Logits) -> Logits:
        return self.filter_string(chunk, logits)

    def filter_string(self, chunk: str, logits: Logits) -> Logits:
        for index, token in enumerate(logits.vocab):
            if not self.is_prefix(chunk + token):
                logits.all_logits[index] = -math.inf
        return logits

    def is_prefix(self, chunk: str) -> bool:
        for pattern in self.patterns:
            if chunk == pattern[: len(chunk)] and len(chunk) <= len(pattern):
                return True
        return False

    def complete(self, chunk: str) -> bool:
        for pattern in self.patterns:
            if chunk == pattern:
                return True
        return False


class FilterString(Filter):
    stop_len: int = 0

    def filter(self, chunk: str, logits: Logits) -> Logits:
        self.stop_len = len(self.patterns[0])
        for index, token in enumerate(logits.vocab):
            if not self.check_string(chunk + token):
                logits.all_logits[index] = -math.inf
        return logits

    def check_string(self, chunk: str) -> bool:
        quote_pos = chunk.find('"')
        if quote_pos == -1:
            return True
        if '\\"' in chunk:
            return False
        after_quote = len(chunk) - quote_pos
        if after_quote > self.stop_len:
            return False
        else:
            for i, c in enumerate(chunk[quote_pos:]):
                if self.patterns[0][i] != c:
                    return False
        return True

    def complete(self, chunk: str) -> bool:
        stop_len = len(self.patterns[0])
        return len(chunk) >= stop_len and chunk[-stop_len:] == self.patterns[0]


class FilterNumber(Filter):
    number_machine: NumberMachine
    ALLOWED: frozenset[str]

    @classmethod
    def create(cls, patterns: list[str]) -> "FilterNumber":
        return cls(
            patterns=patterns,
            number_machine=NumberMachine(stop=patterns[0]),
            ALLOWED=frozenset("-0123456789." + patterns[0]),
        )

    def filter(self, chunk: str, logits: Logits) -> Logits:

        for index, token in enumerate(logits.vocab):
            if not set(
                token
            ) <= self.ALLOWED or not self.number_machine.is_number_prefix(
                chunk + token
            ):
                logits.all_logits[index] = -math.inf
        return logits

    def complete(self, chunk: str) -> bool:
        return self.number_machine.is_number(chunk)
