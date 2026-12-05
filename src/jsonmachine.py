import math
from pydantic import BaseModel
from pydantic import ConfigDict
from enum import Enum
from .getdata import FunctionsData
from .logits import Logits

class MachineState(Enum):
    OBJECT_START = "OBJECT START"
    ITEM_PROMPT = "ITEM PROMPT"
    ITEM_NAME = "ITEM NAME"
    ITEM_PARAMS = "ITEM PARAMS"
    OBJECT_END = "OBJECT END"
    ERROR = "ERROR"
    FINISHED = "FINISHED"

MS = MachineState

class ItemState(Enum):
    KEY = "KEY"
    VALUE = "VALUE"

class JsonMachine(BaseModel):
    functions: FunctionsData
    selected_function : str = ""
    current_param: tuple[str, str] = ("", "")
    state: MachineState = MachineState.OBJECT_START 
    chunk: str = ""

    def filterLogits(self, logits: Logits) -> Logits:
        filter_func = {
                MS.OBJECT_START: self.filterObjectStart,
                MS.ITEM_PROMPT: self.filterItemPrompt,
                MS.ITEM_NAME: self.filterItemName,
                MS.ITEM_PARAMS: self.filterItemParams,
                MS.OBJECT_END: self.filterObjectEnd,
                }
        logits = filter_func[self.state](logits)
        return logits

    def filterObjectStart(self, logits:Logits)-> Logits:
        expected = "{\n"
        print("vocabul size:", len(logits.vocab))
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            toto = f"ext:{extended_chunk},  exp:{expected[:len(extended_chunk)]}\t"
            if not extended_chunk == expected[:len(extended_chunk)]:
                logits.all_logits[index] = -math.inf
            else:
                print(index, toto, "good")
        return logits

    def filterItemPrompt(self, logits:Logits)-> Logits:
        return logits

    def filterItemName(self, logits:Logits)-> Logits:
        return logits

    def filterItemParams(self, logits:Logits)-> Logits:
        return logits

    def filterObjectEnd(self, logits:Logits)-> Logits:
        return logits

