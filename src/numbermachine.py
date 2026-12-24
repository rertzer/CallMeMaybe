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
    def setProceed(self):
        if not self.proceed_dict:
            self.proceed_dict = {
                NS.SIGN: self.proceedSign,
                NS.FIRST_INTEGER: self.proceedFirstInteger,
                NS.INTEGER: self.proceedInteger,
                NS.DOT: self.proceedDot,
                NS.FRACTIONAL: self.proceedFractional,
                NS.STOP: self.proceedStop,
            }
        return self

    def initialize(self):
        self.current = ""
        self.status = NS.SIGN
        self.stop_index = 0

    def isNumberPrefix(self, chunk: str) -> bool:
        self.proceed(chunk)
        return self.status != NS.ERROR

    def isNumber(self, chunk: str) -> bool:
        self.proceed(chunk)
        return self.status == NS.FINISHED

    def proceed(self, chunk: str):
        self.status = NS.SIGN
        self.current = chunk
        self.stop_index = 0

        while self.status != NS.ERROR and self.current:
            item = self.current[0]
            self.current = self.current[1:]
            self.proceed_dict[self.status](item)

    def proceedSign(self, item: str):
        if item == "-":
            self.status = NS.FIRST_INTEGER
        elif self.isDigit(item):
            self.status = NS.INTEGER
        else:
            self.status = NS.ERROR

    def proceedFirstInteger(self, item: str):
        if self.isDigit(item):
            self.status = NS.INTEGER
        else:
            self.status = NS.ERROR

    def proceedInteger(self, item: str):
        if item == ".":
            self.status = NS.DOT
        elif item == self.stop and not self.current:
            self.status = NS.FINISHED
        elif not item.isdigit():
            self.status = NS.ERROR

    def proceedDot(self, item: str):
        if item.isdigit():
            self.status = NS.FRACTIONAL
        else:
            self.status = NS.ERROR

    def proceedFractional(self, item: str):
        if item == self.stop[0]:
            self.status = NS.STOP
            self.proceedStop(item)
        elif not item.isdigit():
            self.status = NS.ERROR

    def proceedStop(self, item: str):
        if self.stop_index == len(self.stop):
            self.status = NS.ERROR
        elif item == self.stop[self.stop_index]:
            if self.stop_index == len(self.stop) - 1 and not self.current:
                self.status = NS.FINISHED
            else:
                self.stop_index += 1
        else:
            self.status = NS.ERROR

    def isDigit(self, item: str) -> bool:
        return set(item) <= self.digits
