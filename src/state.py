from typing import Any
from typing import TYPE_CHECKING
from pydantic import BaseModel
from enum import Enum
from .getdata import FuncData, FunctionsData
from .logits import Logits
from . import filter as ft
from .position import Position as PS
from abc import ABC, abstractmethod


if TYPE_CHECKING:
    from .jsonmachine import JsonMachine

class State(ABC, BaseModel):
    filter: ft.Filter | None = None
    position: PS = PS.MIDDLE
    patterns: list[str] = []

    @abstractmethod
    def initialize(self, machine: JsonMachine)->None:
        pass

    def filterLogits(self, chunk:str, logits: Logits)-> Logits:
        assert isinstance(self.filter, ft.Filter)
        return self.filter.filter(chunk, logits) 

    @abstractmethod
    def complete(self, chunk: str)-> bool:
        pass

    @abstractmethod
    def getIndex(self)->int:
        pass

class StateStart(State):

    def initialize(self, machine: JsonMachine)->None:
        self.position = machine.position
        self.setPattern(machine.prompt)
        self.filter = ft.Filter(patterns=self.patterns)

    def setPattern(self, prompt:str)->None:
        pattern = f"\t{{\n\t\t\"prompt\": \"{prompt}\",\n\t\t\"name\": "
        if self.position == PS.FIRST:
            pattern = "[\n" + pattern
        self.patterns =  [pattern]

    def complete(self, chunk: str)->bool:
        return chunk == self.patterns[0]

    def getIndex(self)->int:
        return -1


class StateNameValue(State):
    index: int = -1

    def initialize(self, machine: JsonMachine)->None:
        self.patterns = [ f"\"{func["name"]}\",\n" for func in machine.functions]
        self.filter = ft.Filter(patterns=self.patterns)

    def complete(self, chunk: str)->bool:
        for  i, pattern in enumerate(self.patterns):
            if chunk == pattern:
                self.index = i
                return True
        return False

    def getIndex(self)->int:
        return self.index

class StateParamsStart(State):

    def initialize(self, machine: JsonMachine)->None:
        self.patterns = ["\t\t\"parameters\": {"]
        self.filter = ft.Filter(patterns=self.patterns)

    def complete(self, chunk: str)->bool:
        return chunk == self.patterns[0]

    def getIndex(self)->int:
        return -1

class StateParamKey(State):
    index:int = -1

    def initialize(self, machine: JsonMachine)->None:
        self.index = machine.params_index
        pattern =  f"\"{machine.params[self.index][0]}\": "
        if machine.params[self.index][1] == "string":
            pattern += "\""
        if self.index != 0:
            pattern = " " + pattern
        self.patterns = [pattern] 
        self.filter = ft.Filter(patterns=self.patterns)

    def complete(self, chunk:str)->bool:
        return chunk == self.patterns[0]

    def getIndex(self)->int:
        return self.index

class StateParamValueNumber(State):
    def initialize(self, machine: JsonMachine)->None:
        stops = self.getStop(machine.isLastParam())
        self.filter = ft.FilterNumber(patterns=stops)

    def getStop(self, last: bool)-> list[str]:
        stop = ","
        if last:
            stop = "}\n"
        return [stop]

    def complete(self, chunk:str)->bool:
        assert isinstance(self.filter, ft.Filter)
        return self.filter.complete(chunk)

    def getIndex(self)->int:
        return -1
    

class StateParamValueString(State):
    def initialize(self, machine: JsonMachine)->None:
        stops = self.getStop(machine.isLastParam())
        self.filter = ft.FilterString(patterns=stops)

    def getStop(self, last: bool)-> list[str]:
        stop = "\","
        if last:
            stop = "\"}\n"
        return [stop]

    def complete(self, chunk:str)->bool:
        assert isinstance(self.filter, ft.Filter)
        return self.filter.complete(chunk)

    def getIndex(self)->int:
        return -1

class StateParamsEnd(State):
    def initialize(self, machine: JsonMachine)-> None:
        print("INIT STATE PARAMS END")
        self.setPatterns(machine.position == PS.LAST)
        self.filter = ft.Filter(patterns=self.patterns)

    def setPatterns(self, last: bool)->None:
        if last:
            self.patterns = ["\t}\n]\n"]
        else:
            self.patterns = ["\t},\n"]

    def complete(self, chunk:str)->bool:
        finished = chunk == self.patterns[0]
        if finished:
            print(f"STATE PARAMS END |{chunk}|{self.patterns[0]}|")
        return finished

    def getIndex(self)->int:
        return -1
