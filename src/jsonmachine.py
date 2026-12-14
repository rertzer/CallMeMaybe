import re
from typing import Any
from pydantic import BaseModel
from enum import Enum
from .getdata import FunctionsData
from .logits import Logits
from .numbermachine import NumberMachine
from . import filter as ft

class MachineState(Enum):
    START = "OBJECT START"
    ITEM_NAME_VALUE = "ITEM NAME VALUE"
    ITEM_PARAMS_START = "ITEM PARAMS START"
    ITEM_PARAMS_KEY = "ITEM PARAMS KEY"
    ITEM_PARAMS_VALUE_NUMBER = "number"
    ITEM_PARAMS_VALUE_STRING = "string"
    ITEM_PARAMS_END_NUMBER = "ITEM PARAMS END NUMBER"
    ITEM_PARAMS_END_STRING = "ITEM PARAMS END STRING"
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
    filter: ft.Filter | None = None 
    position: str = "" 

    def initialize(self, prompt:str, position:str):
        self.selected_function = ""
        self.current_param = ("","")
        self.state: MachineState = MS.START
        self.chunk: str = ""
        self.prompt = prompt
        self.params = []
        self.params_index = 0
        self.number_machine.initialize()
        self.filter = None
        self.position = position


    def filterLogits(self, logits: Logits) -> Logits:
        if not self.filter:
            self.setFilter() 
        assert isinstance(self.filter, ft.Filter)
        return self.filter.filter(self.chunk, logits) 

    def setFilter(self):
        filters = {
                MS.START: (ft.Filter, self.getPattern), 
                MS.ITEM_NAME_VALUE: (ft.Filter, self.getFuncNames),
                MS.ITEM_PARAMS_START: (ft.Filter, self.getPattern),
                MS.ITEM_PARAMS_KEY: (ft.Filter, self.getParamNamePattern),
                MS.ITEM_PARAMS_VALUE_NUMBER: (ft.FilterNumber, self.getStop),
                MS.ITEM_PARAMS_VALUE_STRING : (ft.FilterString, self.getStop),
                MS.ITEM_PARAMS_END_NUMBER: (ft.Filter, self.getPattern),
                MS.ITEM_PARAMS_END_STRING: (ft.Filter, self.getPattern),
                }
        print("SET FILTER", self.state)
        filter = filters[self.state]
        self.filter = filter[0](patterns=filter[1]())

    def isPrefix(self, chunk:str, expected:str)->bool:
            return chunk == expected[:len(chunk)] and len(chunk) <= len(expected)

    def getFuncNames(self)-> list[str]:
        return [f"\"{func["name"]}\",\n" for func in self.functions]

    def getStop(self)-> list[str]:
        if self.params_index == len(self.params) - 1:
            return ["}"]
        return [","]
 
    def addToken(self, next_token:str) -> None:
        self.chunk += next_token
        if self.patternComplete():
            self.nextState()

    def patternComplete(self)->bool:
        complete_func = {
            MS.START:self.isPatternComplete, 
            MS.ITEM_NAME_VALUE: self.isNamePatternComplete,
            MS.ITEM_PARAMS_START:self.isPatternComplete, 
            MS.ITEM_PARAMS_KEY: self.isParamKeyComplete,
            MS.ITEM_PARAMS_VALUE_NUMBER : self.isNumberValuePatternComplete,
            MS.ITEM_PARAMS_VALUE_STRING:self.isStringValuePatternComplete,
            MS.ITEM_PARAMS_END_STRING:self.isPatternComplete, 
            MS.ITEM_PARAMS_END_NUMBER:self.isPatternComplete, 
        }
        return complete_func[self.state]() 

    def isPatternComplete(self)->bool:
        return self.chunk == self.getPattern()[0]
    
    def isNamePatternComplete(self) -> bool:
        for  func in self.functions:
            name = func["name"]
            assert isinstance(name, str)

            if self.chunk == f"\"{name}\",\n":
                self.selected_function = name
                self.setParams(func["parameters"]) 
                return True
        return False

    def isParamKeyComplete(self):
        return self.chunk == self.getParamNamePattern()[0]

    def isNumberValuePatternComplete(self)-> bool:
        return self.number_machine.isNumber(self.chunk, self.getStop()[0])

    def isStringValuePatternComplete(self)-> bool:
        return len(self.chunk)> 2 and self.chunk[-2:] == "\""  + self.getStop()[0]

    def setParams(self, parameters: str | dict[str, Any])->None:
        assert isinstance(parameters, dict)
        for k,v in parameters.items():
            assert isinstance(v, dict)
            self.params.append( (k, v["type"]))

    def nextState(self)->None:
        next_states = {
            MS.START : self.afterElse,
            MS.ITEM_NAME_VALUE : self.afterElse,
            MS.ITEM_PARAMS_START : self.afterElse,
            MS.ITEM_PARAMS_KEY:self.afterKey,
            MS.ITEM_PARAMS_VALUE_STRING:self.afterString,
            MS.ITEM_PARAMS_VALUE_NUMBER:self.afterNumber,
            MS.ITEM_PARAMS_END_STRING : self.afterElse,
            MS.ITEM_PARAMS_END_NUMBER : self.afterElse,
            MS.OBJECT_END : self.afterElse,
                }
        next_states[self.state]()
        self.chunk = ""
        self.filter = None
      
    def afterKey(self):
        self.state = MS(self.params[self.params_index][1])

    def afterNumber(self):
        self.params_index += 1
        if self.params_index < len(self.params):
            self.state = MS.ITEM_PARAMS_KEY
        else:
            self.state = MS.ITEM_PARAMS_END_NUMBER 

    def afterString(self):
        self.params_index += 1
        if self.params_index < len(self.params):
            self.state = MS.ITEM_PARAMS_KEY
        else:
            self.state = MS.ITEM_PARAMS_END_STRING
    def afterElse(self):
        next_state = {
            MS.START:MS.ITEM_NAME_VALUE,
            MS.ITEM_NAME_VALUE:MS.ITEM_PARAMS_START,
            MS.ITEM_PARAMS_START: MS.ITEM_PARAMS_KEY,
            MS.ITEM_PARAMS_END_NUMBER:MS.OBJECT_END,
            MS.ITEM_PARAMS_END_STRING:MS.OBJECT_END,
        }
        self.state = next_state[self.state]
    
    def getPattern(self)->list[str]:
        patterns = {
                MS.START: f"\t{{\n\t\t\"prompt\": \"{self.prompt}\",\n\t\t\"name\": ",
                MS.ITEM_PARAMS_START: "\t\t\"parameters\": {" ,
                MS.ITEM_PARAMS_END_NUMBER: "\n\t}",
                MS.ITEM_PARAMS_END_STRING: "\n\t}",
            }
        pattern =patterns[self.state] 
        if self.state == MS.START and self.position == "first":
            pattern = "[\n" + pattern
        if self.state == MS.ITEM_PARAMS_END_NUMBER or self.state == MS.ITEM_PARAMS_END_STRING:
            if self.position == "last":
                pattern += "\n]\n"
            else:
                pattern += ",\n"
        return [pattern]

    def getParamNamePattern(self)->list[str]:
        pattern =  f"\"{self.params[self.params_index][0]}\": "
        if self.params[self.params_index][1] == "string":
            pattern += "\""
        if self.params_index != 0:
            pattern = " " + pattern
        return [pattern]

    def setPrompt(self, prompt:str)->None:
        self.prompt = prompt

    def finished(self)->bool:
        return self.state == MS.OBJECT_END
