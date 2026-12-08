import math
import re
from typing import Any
from pydantic import BaseModel
from pydantic import ConfigDict
from enum import Enum
from .getdata import FunctionsData
from .logits import Logits
from .numbermachine import NumberMachine

class MachineState(Enum):
    START = "OBJECT START"
    ITEM_NAME_VALUE = "ITEM NAME VALUE"
    ITEM_PARAMS_START = "ITEM PARAMS START"
    ITEM_PARAMS_KEY = "ITEM PARAMS KEY"
    ITEM_PARAMS_VALUE = "ITEM PARAMS VALUE"
    ITEM_PARAMS_END = "ITEM PARAMS END"
    OBJECT_END = "OBJECT END"
    ERROR = "ERROR"
    FINISHED = "FINISHED"

MS = MachineState

class JsonMachine(BaseModel):
    functions: FunctionsData
    selected_function : str = ""
    current_param: tuple[str, str] = ("", "")
    state: MachineState = MS.START 
    chunk: str = ""
    prompt: str = ""
    params: list[tuple[str,str]] = []
    params_index: int = 0
    number_machine: NumberMachine = NumberMachine()

    def filterLogits(self, logits: Logits) -> Logits:
        filter_func = {
                MS.START: self.filterPatternString,
                MS.ITEM_NAME_VALUE: self.filterItemNameValue,
                MS.ITEM_PARAMS_START: self.filterPatternString,
                MS.ITEM_PARAMS_KEY: self.filterItemParamsKey,
                MS.ITEM_PARAMS_VALUE: self.filterItemParamsValue,
                MS.ITEM_PARAMS_END: self.filterPatternString,
                }
        logits = filter_func[self.state](logits)
        return logits

    def isPrefix(self, chunk:str, expected:str)->bool:
            return chunk == expected[:len(chunk)] and len(chunk) <= len(expected)


    def filterString(self, logits:Logits, expected:str)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            if not self.isPrefix(extended_chunk, expected):
                logits.all_logits[index] = -math.inf
        return logits

    def filterPatternString(self, logits:Logits)-> Logits:
        expected = self.getPattern() 
        return self.filterString(logits, expected)

    def filterItemParamsKey(self, logits:Logits)-> Logits:
        expected = self.getParamNamePattern()
        return self.filterString(logits, expected)

    def filterItemNameValue(self, logits:Logits)-> Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            valid = False
            for name in (func["name"] for func in self.functions):
                assert isinstance(name, str)
                name = f"\"{name}\",\n"
                if self.isPrefix(extended_chunk, name):
                    valid = True
                    break
            if not valid:
                logits.all_logits[index] = -math.inf
        return logits

    def filterItemParamsValue(self, logits:Logits)-> Logits:
        types = {
                "number" : self.filterParamNumberPattern,
                "string" : self.filterParamStringPattern,
                "boolean": self.filterParamBooleanPattern
                }
        return types[self.params[self.params_index][1]](logits)

    def filterParamNumberPattern(self, logits:Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            if not self.number_machine.isNumberPrefix(extended_chunk, self.getNumberStop()):
                logits.all_logits[index] = -math.inf
        return logits

    def filterParamStringPattern(self, logits:Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            PATTERN = r'^"(?:[^"\\]|\\.)*"?$'
            if not re.search(PATTERN, extended_chunk):
                logits.all_logits[index] = -math.inf

        return logits

    def filterParamBooleanPattern(self, logits:Logits)->Logits:
        return logits

    def addToken(self, next_token:str) -> None:
        self.chunk += next_token
        if self.patternComplete():
            self.nextState()

    def patternComplete(self)->bool:
        if self.state == MS.ITEM_NAME_VALUE:
            return self.nameValueComplete()
        elif self.state == MS.ITEM_PARAMS_KEY:
            return self.paramsCompleteKey()
        elif self.state == MS.ITEM_PARAMS_VALUE:
            return self.paramsCompleteValue()
        else:
            return self.chunk == self.getPattern() 

    def nameValueComplete(self) -> bool:
        for  func in self.functions:
            name = func["name"]
            assert isinstance(name, str)

            if self.chunk == f"\"{name}\"\n":
                self.selected_function = name
                self.setParams(func["parameters"]) 
                print("THE SELECTED FUNCTION IS:", name)
                print("PARAMETERS ARE: ", self.params)
                return True
        return False

    def paramsCompleteKey(self):
        if self.chunk == self.getParamNamePattern():
            self.chunk = ""
            self.state = MS.ITEM_PARAMS_VALUE
        return False 

    def paramsCompleteValue(self):
        complete = self.paramsValueComplete()
        if complete:
            self.state = MS.ITEM_PARAMS_KEY 
            self.chunk = ""
            self.params_index += 1
        return complete and self.params_index == len(self.params) 

    def paramsValueComplete(self):
        types = {
                "number" : self.completeParamNumberPattern,
                "string" : self.completeParamStringPattern,
                # "boolean": self.completeParamBooleanPattern
                }
        return types[self.params[self.params_index][1]]()

    def completeParamNumberPattern(self)->bool:
        return self.number_machine.isNumber(self.chunk, self.getNumberStop())

    def completeParamStringPattern(self)->bool:
        PATTERN = r'^"(?:[^"\\]|\\.)*"$'
        return bool(re.search(PATTERN, self.chunk))

    def setParams(self, parameters: str | dict[str, Any])->None:
        assert isinstance(parameters, dict)
        for k,v in parameters.items():
            assert isinstance(v, dict)
            self.params.append( (k, v["type"]))

    def nextState(self)->None:
        next_state = {
            MS.START:MS.ITEM_NAME_VALUE,
            MS.ITEM_NAME_VALUE:MS.ITEM_PARAMS_START,
            MS.ITEM_PARAMS_START: MS.ITEM_PARAMS_KEY,
            MS.ITEM_PARAMS_KEY:MS.ITEM_PARAMS_END,
            MS.ITEM_PARAMS_END:MS.OBJECT_END,
        }
        self.state = next_state[self.state]
        self.chunk = ""
       
    def getPattern(self)->str:
        patterns = {
                MS.START: f"{{\n\"prompt\": \"{self.prompt}\",\n\"name\": ",
                MS.ITEM_PARAMS_START: "\"parameters\": {" ,
                MS.ITEM_PARAMS_END: "\n}\n",
            }
        return patterns[self.state]

    def getParamNamePattern(self)->str:
        pattern =  f"\"{self.params[self.params_index][0]}\": "
        if self.params_index != 0:
            pattern = " " + pattern
        return pattern


    def getNumberStop(self)->str:
        if self.params_index == len(self.params) - 1:
            return "}"
        return ","
        



    def setPrompt(self, prompt:str)->None:
        self.prompt = prompt

    def finished(self)->bool:
        return self.state == MS.OBJECT_END

