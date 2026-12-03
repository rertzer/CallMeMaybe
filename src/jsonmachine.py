from pydantic import BaseModel
from pydantic import ConfigDict
from enum import Enum
from .getdata import FunctionsData

class MachineState(Enum):
    OBJECT_START = "OBJECT START"
    ITEM_PROMPT = "ITEM PROMPT"
    ITEM_NAME = "ITEM NAME"
    ITEM_PARAMS = "ITEM PARAMS"
    OBJECT_END = "OBJECT END"
    ERROR = "ERROR"
    FINISHED = "FINISHED"

class ItemState(Enum):
    KEY = "KEY"
    VALUE = "VALUE"

class JsonMachine(BaseModel):
    functions: FunctionsData
    selected_function : str = ""
    current_param: tuple[str, str] = ("", "")
    state: MachineState = MachineState.OBJECT_START 


