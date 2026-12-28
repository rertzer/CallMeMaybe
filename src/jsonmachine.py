from typing import Any
from pydantic import BaseModel
from enum import Enum
from .getdata import FunctionsData
from .logits import Logits
from . import state as st
from .position import Position as PS
from . import color as cl
from .function import Function


class MachineState(Enum):
    START = "OBJECT START"
    NAME = "ITEM NAME VALUE"
    PARAMS_START = "ITEM PARAM START"
    PARAM_KEY = "ITEM PARAM KEY"
    PARAM_NUMBER = "number"
    PARAM_STRING = "string"
    PARAM_BOOLEAN = "boolean"
    PARAMS_END = "ITEM PARAM END NUMBER"
    END = "OBJECT END"


MS = MachineState


class JsonMachine(BaseModel):
    functions: FunctionsData
    selected_function: Function | None = None
    state: MachineState = MS.START
    chunk: str = ""
    prompt: str = ""
    position: PS = PS.MIDDLE
    state_machine: st.State | None = None
    states: dict[MS, type[st.State]] = {
        MS.START: st.StateStart,
        MS.NAME: st.StateNameValue,
        MS.PARAMS_START: st.StateParamsStart,
        MS.PARAM_KEY: st.StateParamKey,
        MS.PARAM_NUMBER: st.StateParamValueNumber,
        MS.PARAM_STRING: st.StateParamValueString,
        MS.PARAM_BOOLEAN: st.StateParamValueBoolean,
        MS.PARAMS_END: st.StateParamsEnd,
    }

    def filter_logits(self, logits: Logits) -> Logits:
        if not self.state_machine:
            cl.print_cyan(f"SET STATE {self.state}")
            self.state_machine = self.states[self.state]()
            self.state_machine.initialize(machine=self)
        return self.state_machine.filter_logits(self.chunk, logits)

    def initialize(self, position: PS, prompt: str = ""):
        if self.selected_function:
            self.selected_function.reset()
            self.selected_function = None 
        self.state: MachineState = MS.START
        self.state_machine = None
        self.chunk: str = ""
        self.prompt = prompt
        self.position = position

    def is_last_param(self) -> bool:
        if self.selected_function:
            return self.selected_function.is_last_parameter()
        return True

    def has_params(self) -> bool:
        return bool(self.selected_function and len(self.selected_function.parameters) > 0)

    def add_token(self, next_token: str) -> None:
        self.chunk += next_token
        assert isinstance(self.state_machine, st.State)
        if self.state_machine.complete(self.chunk):
            self.next_state()

    def next_state(self) -> None:
        match self.state:
            case MS.START:
                self.state = MS.NAME
            case MS.NAME:
                self.set_selected_function()
                self.state = MS.PARAMS_START
            case MS.PARAMS_START:
                if self.has_params():
                    self.state = MS.PARAM_KEY
                else:
                    self.state = MS.PARAMS_END
            case MS.PARAM_KEY:
                if self.selected_function:
                    self.state = MS(self.selected_function.get_parameter()[1])
            case (
                MS.PARAM_STRING
                | MS.PARAM_NUMBER
                | MS.PARAM_BOOLEAN
            ):
                if self.selected_function:
                    self.state = (
                        MS.PARAMS_END
                        if self.selected_function.is_last_parameter()
                        else MS.PARAM_KEY
                    )
                    self.selected_function.next_param()

            case MS.PARAMS_END:
                self.state = MS.END
            case MS.END:
                pass

        self.chunk = ""
        self.state_machine = None

    def set_selected_function(self) -> None:
        assert isinstance(self.state_machine, st.State)
        self.selected_function = self.functions[self.state_machine.get_index()] 

    def finished(self) -> bool:
        return self.state == MS.END
