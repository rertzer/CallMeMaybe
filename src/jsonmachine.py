import math
import re
from typing import Any
from pydantic import BaseModel
from pydantic import model_validator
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
    ITEM_PARAMS_VALUE_NUMBER = "ITEM PARAMS VALUE NUMBER"
    ITEM_PARAMS_VALUE_STRING = "ITEM PARAMS VALUE STRING"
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
    filter: ft.Filter | None = None 


    def filterLogits(self, logits: Logits) -> Logits:
        if not self.filter:
            self.setFilter() 
        assert isinstance(self.filter, ft.Filter)
        logits = self.filter.filter(self.chunk, logits) 
        return logits

    def setFilter(self):
        my_filters = {
                MS.START: (ft.Filter, self.getPattern), 
                MS.ITEM_NAME_VALUE: (ft.Filter, self.getFuncNames),
                MS.ITEM_PARAMS_START: (ft.Filter, self.getPattern),
                MS.ITEM_PARAMS_KEY: (ft.Filter, self.getParamNamePattern),
                MS.ITEM_PARAMS_VALUE_NUMBER: (ft.FilterNumber, self.getNumberStop),
                MS.ITEM_PARAMS_VALUE_STRING : (ft.FilterString, self.getRegex),
                MS.ITEM_PARAMS_END: (ft.Filter, self.getPattern),
                }
        my_filter = my_filters[self.state]
        filter = my_filter[0]
        patterns = my_filter[1]()
        print("CHANGE FILTER TO STATE", self.state)
        self.filter = filter(patterns=patterns)

    def isPrefix(self, chunk:str, expected:str)->bool:
            return chunk == expected[:len(chunk)] and len(chunk) <= len(expected)

    def getFuncNames(self)-> list[str]:
        return [f"\"{func["name"]}\",\n" for func in self.functions]

    def getRegex(self)-> list[str]:
        return [r'^"(?:[^"\\]|\\.)*"?$']

    def getNumberStop(self)-> list[str]:
        if self.params_index == len(self.params) - 1:
            return ["}"]
        return [","]
 
    def addToken(self, next_token:str) -> None:
        self.chunk += next_token
        if self.patternComplete():
            self.nextState()

    def patternComplete(self)->bool:
        if self.state == MS.ITEM_NAME_VALUE:
            return self.nameValueComplete()
        elif self.state == MS.ITEM_PARAMS_KEY:
            return self.paramsCompleteKey()
        elif self.state == MS.ITEM_PARAMS_VALUE_NUMBER or self.state == MS.ITEM_PARAMS_VALUE_STRING:
            return self.paramsCompleteValue()
        else:
            return self.chunk == self.getPattern()[0] 

    def nameValueComplete(self) -> bool:
        for  func in self.functions:
            name = func["name"]
            assert isinstance(name, str)

            if self.chunk == f"\"{name}\",\n":
                self.selected_function = name
                self.setParams(func["parameters"]) 
                print("THE SELECTED FUNCTION IS:", name)
                print("PARAMETERS ARE: ", self.params)
                return True
        return False

    def paramsCompleteKey(self):
        types = {
                "number" : MS.ITEM_PARAMS_VALUE_NUMBER,
                "string" : MS.ITEM_PARAMS_VALUE_STRING
                }
        expected = self.getParamNamePattern()[0]
        if self.chunk == expected:
            self.chunk = ""
            self.state = types[self.params[self.params_index][1]]
            self.setFilter()
        return False 

    def paramsCompleteValue(self):
        complete = self.paramsValueComplete()
        if complete:
            self.state = MS.ITEM_PARAMS_KEY 
            self.chunk = ""
            self.params_index += 1
            self.setFilter()
        return complete and self.params_index == len(self.params) 

    def paramsValueComplete(self):
        types = {
                "number" : self.completeParamNumberPattern,
                "string" : self.completeParamStringPattern,
                }
        return types[self.params[self.params_index][1]]()

    def completeParamNumberPattern(self)->bool:
        return self.number_machine.isNumber(self.chunk, self.getNumberStop()[0])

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
        self.setFilter()
        print("next state is", self.state)
       
    def getPattern(self)->list[str]:
        patterns = {
                MS.START: f"{{\n\"prompt\": \"{self.prompt}\",\n\"name\": ",
                MS.ITEM_PARAMS_START: "\"parameters\": {" ,
                MS.ITEM_PARAMS_END: "\n}\n",
            }
        return [patterns[self.state]]

    def getParamNamePattern(self)->list[str]:
        pattern =  f"\"{self.params[self.params_index][0]}\": "
        if self.params_index != 0:
            pattern = " " + pattern
        return [pattern]


       

    def setPrompt(self, prompt:str)->None:
        self.prompt = prompt

    def finished(self)->bool:
        return self.state == MS.OBJECT_END

