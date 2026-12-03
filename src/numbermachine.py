from pydantic import BaseModel
from pydantic import ConfigDict
from enum import Enum


class NumberStatus(Enum):
    START = "START"
    SIGN = "SIGN"
    INTEGER = "INTEGER"
    DOT = "DOT"
    FRACTIONAL = "FRACTIONAL"
    ERROR = "ERROR"
    FINISHED = "FINISHED"


class NumberMachime(BaseModel):
    current_string: str = ""
    status : NumberStatus = NumberStatus.START
