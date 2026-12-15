import re
from typing import Any
from pydantic import BaseModel
from enum import Enum
from .getdata import FuncData, FunctionsData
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
    ITEM_PARAMS_END = "ITEM PARAMS END NUMBER"
    OBJECT_END = "OBJECT END"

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
                MS.START: (ft.Filter, self.getPatternStart), 
                MS.ITEM_NAME_VALUE: (ft.Filter, self.getFuncNames),
                MS.ITEM_PARAMS_START: (ft.Filter, self.getPatternParamStart),
                MS.ITEM_PARAMS_KEY: (ft.Filter, self.getParamNamePattern),
                MS.ITEM_PARAMS_VALUE_NUMBER: (ft.FilterNumber, self.getStopNumber),
                MS.ITEM_PARAMS_VALUE_STRING : (ft.FilterString, self.getStopString),
                MS.ITEM_PARAMS_END: (ft.Filter, self.getPatternParamsEnd),
                }
        print("SET FILTER", self.state)
        filter = filters[self.state]
        self.filter = filter[0](patterns=filter[1]())

    def getPatternStart(self)->list[str]:
        pattern = f"\t{{\n\t\t\"prompt\": \"{self.prompt}\",\n\t\t\"name\": "
        if self.position == "first":
            pattern = "[\n" + pattern
        return [pattern]

    def getPatternParamStart(self)->list[str]:
        return ["\t\t\"parameters\": {"]

    def getPatternParamsEnd(self)->list[str]:
        if self.position == "last":
            return ["\t}\n]\n"]
        return ["\t},\n"]

    def getFuncNames(self)-> list[str]:
        return [self.getFuncNamePatternByFunc(func) for func in self.functions]

    def getFuncNamePatternByFunc(self, func:FuncData)->str:
        return  f"\"{func["name"]}\",\n"

    def getParamNamePattern(self)->list[str]:
        pattern =  f"\"{self.params[self.params_index][0]}\": "
        if self.params[self.params_index][1] == "string":
            pattern += "\""
        if self.params_index != 0:
            pattern = " " + pattern
        return [pattern]

    def getStopNumber(self)-> list[str]:
        stop = ","
        if self.params_index == len(self.params) - 1:
            stop = "}\n"
        return [stop]

    def getStopString(self)->list[str]:
        stop = "\","
        if self.params_index == len(self.params) - 1:
            stop = "\"}\n"
        return [stop]

    def addToken(self, next_token:str) -> None:
        self.chunk += next_token
        if self.patternComplete():
            self.nextState()

    def patternComplete(self)->bool:
        complete_func = {
            MS.START:self.isPatternComplete, 
            MS.ITEM_NAME_VALUE: self.isNamePatternComplete,
            MS.ITEM_PARAMS_START:self.isPatternComplete, 
            MS.ITEM_PARAMS_KEY: self.isPatternComplete,
            MS.ITEM_PARAMS_VALUE_NUMBER : self.isNumberValuePatternComplete,
            MS.ITEM_PARAMS_VALUE_STRING:self.isStringValuePatternComplete,
            MS.ITEM_PARAMS_END:self.isPatternComplete, 
        }
        return complete_func[self.state]() 

    def isPatternComplete(self)->bool:
        pattern_func = {
            MS.START: self.getPatternStart, 
            MS.ITEM_PARAMS_START: self.getPatternParamStart,
            MS.ITEM_PARAMS_KEY: self.getParamNamePattern,
            MS.ITEM_PARAMS_END: self.getPatternParamsEnd,
                }
        return self.chunk == pattern_func[self.state]()[0]
    
    def isNamePatternComplete(self) -> bool:
        for  func in self.functions:
            name = func["name"]
            assert isinstance(name, str)
            if self.chunk == self.getFuncNamePatternByFunc(func):
                self.selected_function = name
                self.setParams(func["parameters"]) 
                return True
        return False

    def isNumberValuePatternComplete(self)-> bool:
        return self.number_machine.isNumber(self.chunk, self.getStopNumber()[0])

    def isStringValuePatternComplete(self)-> bool:
        stop_len = len(self.getStopString()[0])
        print(f"|{self.chunk[-stop_len:]}|, |{self.getStopString()[0]}|")
        return len(self.chunk)>= stop_len and self.chunk[-stop_len:] ==  self.getStopString()[0]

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
            MS.ITEM_PARAMS_VALUE_STRING:self.afterValue,
            MS.ITEM_PARAMS_VALUE_NUMBER:self.afterValue,
            MS.ITEM_PARAMS_END : self.afterElse,
            MS.OBJECT_END : self.afterElse,
                }
        next_states[self.state]()
        self.chunk = ""
        self.filter = None
      
    def afterKey(self):
        self.state = MS(self.params[self.params_index][1])

    def afterValue(self):
        self.params_index += 1
        if self.params_index < len(self.params):
            self.state = MS.ITEM_PARAMS_KEY
        else:
            self.state = MS.ITEM_PARAMS_END 


    def afterElse(self):
        next_state = {
            MS.START:MS.ITEM_NAME_VALUE,
            MS.ITEM_NAME_VALUE:MS.ITEM_PARAMS_START,
            MS.ITEM_PARAMS_START: MS.ITEM_PARAMS_KEY,
            MS.ITEM_PARAMS_END:MS.OBJECT_END,
        }
        self.state = next_state[self.state]
    
    def finished(self)->bool:
        return self.state == MS.OBJECT_END

  
