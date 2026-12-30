from typing import Any
from pydantic import BaseModel
from pydantic import model_validator
from enum import Enum


class NumberStatus(Enum):
    SIGN = "SIGN"
    FIRST_INTEGER = "FIRST_INTEGER"
    INTEGER = "INTEGER"
    DOT = "DOT"
    FRACTIONAL = "FRACTIONAL"
    STOP = "STOP"
    ERROR = "ERROR"
    FINISHED = "FINISHED"


NS = NumberStatus


class NumberMachine(BaseModel):
    current: str = ""
    stop: str
    stop_index: int = 0
    status: NumberStatus = NS.SIGN
    proceed_dict: dict[NS, Any] = {}
    digits: frozenset[str] = frozenset("0123456789")

    @model_validator(mode="after")
    def set_proceed(self) -> "NumberMachine":
        if not self.proceed_dict:
            self.proceed_dict = {
                NS.SIGN: self.proceed_sign,
                NS.FIRST_INTEGER: self.proceed_first_integer,
                NS.INTEGER: self.proceed_integer,
                NS.DOT: self.proceed_dot,
                NS.FRACTIONAL: self.proceed_fractional,
                NS.STOP: self.proceed_stop,
            }
        return self

    def initialize(self) -> None:
        self.current = ""
        self.status = NS.SIGN
        self.stop_index = 0

    def is_number_prefix(self, chunk: str) -> bool:
        self.proceed(chunk)
        return self.status != NS.ERROR

    def is_number(self, chunk: str) -> bool:
        self.proceed(chunk)
        return self.status == NS.FINISHED

    def proceed(self, chunk: str) -> None:
        self.status = NS.SIGN
        self.current = chunk
        self.stop_index = 0

        while self.status != NS.ERROR and self.current:
            item = self.current[0]
            self.current = self.current[1:]
            self.proceed_dict[self.status](item)

    def proceed_sign(self, item: str) -> None:
        if item == "-":
            self.status = NS.FIRST_INTEGER
        elif self.is_digit(item):
            self.status = NS.INTEGER
        else:
            self.status = NS.ERROR

    def proceed_first_integer(self, item: str) -> None:
        if self.is_digit(item):
            self.status = NS.INTEGER
        else:
            self.status = NS.ERROR

    def proceed_integer(self, item: str) -> None:
        if item == ".":
            self.status = NS.DOT
        elif item == self.stop and not self.current:
            self.status = NS.FINISHED
        elif not item.isdigit():
            self.status = NS.ERROR

    def proceed_dot(self, item: str) -> None:
        if item.isdigit():
            self.status = NS.FRACTIONAL
        else:
            self.status = NS.ERROR

    def proceed_fractional(self, item: str) -> None:
        if item == self.stop[0]:
            self.status = NS.STOP
            self.proceed_stop(item)
        elif not item.isdigit():
            self.status = NS.ERROR

    def proceed_stop(self, item: str) -> None:
        if self.stop_index == len(self.stop):
            self.status = NS.ERROR
        elif item == self.stop[self.stop_index]:
            if self.stop_index == len(self.stop) - 1 and not self.current:
                self.status = NS.FINISHED
            else:
                self.stop_index += 1
        else:
            self.status = NS.ERROR

    def is_digit(self, item: str) -> bool:
        return set(item) <= self.digits
