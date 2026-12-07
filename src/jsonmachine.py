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
    OBJECT_START = "OBJECT START"
    ITEM_PROMPT_KEY = "ITEM PROMPT KEY"
    ITEM_PROMPT_VALUE = "ITEM PROMPT VALUE"
    ITEM_NAME_KEY = "ITEM NAME KEY"
    ITEM_NAME_VALUE = "ITEM NAME VALUE"
    ITEM_PARAMS_KEY = "ITEM PARAMS KEY"
    ITEM_PARAMS = "ITEM PARAMS"
    ITEM_PARAMS_END = "ITEM PARAMS END"
    OBJECT_END = "OBJECT END"
    ERROR = "ERROR"
    FINISHED = "FINISHED"

MS = MachineState

class ItemState(Enum):
    KEY = "KEY"
    VALUE = "VALUE"

IS = ItemState

class JsonMachine(BaseModel):
    functions: FunctionsData
    selected_function : str = ""
    current_param: tuple[str, str] = ("", "")
    state: MachineState = MS.OBJECT_START 
    item_state: ItemState = IS.KEY
    chunk: str = ""
    prompt: str = ""
    params: list[tuple[str,str]] = []
    params_index: int = 0
    number_machine: NumberMachine = NumberMachine()

    def filterLogits(self, logits: Logits) -> Logits:
        filter_func = {
                MS.OBJECT_START: self.filterPatternString,
                MS.ITEM_PROMPT_KEY: self.filterPatternString,
                MS.ITEM_PROMPT_VALUE: self.filterPatternString,
                MS.ITEM_NAME_KEY: self.filterPatternString,
                MS.ITEM_NAME_VALUE: self.filterItemNameValue,
                MS.ITEM_PARAMS_KEY: self.filterPatternString,
                MS.ITEM_PARAMS: self.filterItemParams,
                MS.ITEM_PARAMS_END: self.filterPatternString,
                MS.OBJECT_END: self.filterObjectEnd,
                }
        logits = filter_func[self.state](logits)
        return logits

    def isPrefix(self, chunk:str, expected:str)->bool:
            return chunk == expected[:len(chunk)] and len(chunk) <= len(expected)


    def filterString(self, logits:Logits, expected:str)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            toto = f"ext:{extended_chunk},  exp:{expected[:len(extended_chunk)]}\t"
            if not self.isPrefix(extended_chunk, expected):
                logits.all_logits[index] = -math.inf
            else:
                print(index, toto, "good")
        return logits

    def filterPatternString(self, logits:Logits)-> Logits:
        expected = self.getPattern() 
        logits = self.filterString(logits, expected)
        return logits

    def filterItemNameValue(self, logits:Logits)-> Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            valid = False
            for name in (func["name"] for func in self.functions):
                assert isinstance(name, str)
                name = f"\"{name}\"\n"
                toto = f"ext:{extended_chunk},  exp:{name[:len(extended_chunk)]}\t"
                if self.isPrefix(extended_chunk, name):
                    valid = True
                    print(index, toto, "good")
                    break
            if not valid:
                logits.all_logits[index] = -math.inf
        return logits

    def filterItemParams(self, logits:Logits)-> Logits:
        if self.item_state == IS.KEY:
            expected = self.getParamNamePattern()
            return self.filterString(logits, expected)
        else:
            return self.filterParamsValue(logits) 

    def filterObjectEnd(self, logits:Logits)-> Logits:
        return logits

    def filterParamsValue(self, logits:Logits)->Logits:
        types = {
                "number" : self.filterParamNumberPattern,
                "string" : self.filterParamStringPattern,
                # "boolean": self.filterParamBooleanPattern
                }
        return types[self.params[self.params_index][1]](logits)

    def addToken(self, next_token:str) -> None:
        self.chunk += next_token
        if self.patternComplete():
            self.nextState()

    def patternComplete(self)->bool:
        if self.state == MS.ITEM_NAME_VALUE:
            return self.nameValueComplete()
        elif self.state == MS.ITEM_PARAMS:
            return self.paramsComplete()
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

    def paramsComplete(self):
        complete = False
        if self.item_state == IS.KEY:
            if self.chunk == self.getParamNamePattern():
                self.chunk = ""
                self.item_state = IS.VALUE
        else:
            complete = self.paramsValueComplete()
            if complete:
                self.item_state = IS.KEY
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
        if self.state == MS.OBJECT_START:
            self.state = MS.ITEM_PROMPT_KEY
            self.chunk = ""
        elif self.state == MS.ITEM_PROMPT_KEY:
            self.state = MS.ITEM_PROMPT_VALUE
            self.chunk = ""
        elif self.state == MS.ITEM_PROMPT_VALUE:
            self.state = MS.ITEM_NAME_KEY
            self.chunk = ""
        elif self.state == MS.ITEM_NAME_KEY:
            self.state = MS.ITEM_NAME_VALUE
            self.chunk = ""
        elif self.state == MS.ITEM_NAME_VALUE:
            self.state = MS.ITEM_PARAMS_KEY
            self.chunk = ""
        elif self.state == MS.ITEM_PARAMS_KEY:
            self.state = MS.ITEM_PARAMS
            self.chunk = ""
        elif self.state == MS.ITEM_PARAMS:
            self.state = MS.ITEM_PARAMS_END
            self.chunk = ""
        elif self.state == MS.ITEM_PARAMS_END:
            self.state = MS.OBJECT_END
            self.chunk = ""
       
    def getPattern(self)->str:
        patterns = {
                MS.OBJECT_START: "{\n",
                MS.ITEM_PROMPT_KEY: "\"prompt\": ",
                MS.ITEM_PROMPT_VALUE: f"\"{self.prompt}\",\n",
                MS.ITEM_NAME_KEY: "\"name\": " ,
                MS.ITEM_PARAMS_KEY: "\"parameters\": {" ,
                MS.ITEM_PARAMS_END: "\n}\n",
            }
        return patterns[self.state]


    def getParamNamePattern(self)->str:
        pattern =  f"\"{self.params[self.params_index][0]}\": "
        if self.params_index != 0:
            pattern = " " + pattern
        return pattern



    def filterParamNumberPattern(self, logits:Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            toto = f"ext:{extended_chunk}\t"
            if not self.number_machine.isNumberPrefix(extended_chunk, self.getNumberStop()):
                logits.all_logits[index] = -math.inf
            else:
                print(index, toto, "good")
        return logits

    def filterParamStringPattern(self, logits:Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = self.chunk + token
            PATTERN = r'^"(?:[^"\\]|\\.)*"?$'
            if not re.search(PATTERN, extended_chunk):
                logits.all_logits[index] = -math.inf

        return logits

    def getNumberStop(self)->str:
        if self.params_index == len(self.params) - 1:
            return "}"
        return ","
        


    def filterParamBooleanPattern(self, logits:Logits)->Logits:
        return logits

    def setPrompt(self, prompt:str)->None:
        self.prompt = prompt

    def finished(self)->bool:
        return self.state == MS.OBJECT_END

