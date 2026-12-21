from typing import Any
from pydantic import BaseModel
from enum import Enum
from .getdata import  FunctionsData
from .logits import Logits
from . import state as st
from .position import Position as PS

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
    position:  PS = PS.MIDDLE 
    state_machine: st.State | None = None
    states: dict[MS,  type[st.State]] = {MS.START:st.StateStart,
            MS.ITEM_NAME_VALUE:st.StateNameValue,
            MS.ITEM_PARAMS_START:st.StateParamsStart,
            MS.ITEM_PARAMS_KEY:st.StateParamKey,
            MS.ITEM_PARAMS_VALUE_NUMBER:st.StateParamValueNumber,
             MS.ITEM_PARAMS_VALUE_STRING:st.StateParamValueString,
             MS.ITEM_PARAMS_END:st.StateParamsEnd
            }

    def initialize(self, prompt:str, position: PS ):
        self.selected_function = ""
        self.current_param = ("","")
        self.state: MachineState = MS.START
        self.state_machine = None 
        self.chunk: str = ""
        self.prompt = prompt
        self.params = []
        self.params_index = 0
        self.position = position


    def filterLogits(self, logits: Logits) -> Logits:
        if not self.state_machine:
            print("SET STATE", self.state)
            self.state_machine = self.states[self.state]() 
            self.state_machine.initialize(machine=self)
        return self.state_machine.filterLogits(self.chunk, logits)


    def isLastParam(self)->bool:
        return self.params_index == len(self.params) - 1 

    def addToken(self, next_token:str) -> None:
        self.chunk += next_token
        assert isinstance(self.state_machine, st.State)
        if self.state_machine.complete(self.chunk):
            if self.state == MS.ITEM_NAME_VALUE:
                self.setSelectedFunction()        
            self.nextState()

    def setSelectedFunction(self)->None:
        assert isinstance(self.state_machine, st.State)
        func = self.functions[self.state_machine.getIndex()]
        name = func["name"]
        assert isinstance(name, str)
        self.selected_function = name
        self.setParams(func["parameters"])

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
        self.state_machine = None
      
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

