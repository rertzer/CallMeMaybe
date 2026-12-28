from typing import Any
from pydantic import BaseModel
from enum import Enum
from .getdata import FunctionsData
from .logits import Logits
from . import state as st
from .position import Position as PS
from . import color as cl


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
    selected_function: str = ""
    current_param: tuple[str, str] = ("", "")
    state: MachineState = MS.START
    chunk: str = ""
    prompt: str = ""
    params: list[tuple[str, str]] = []
    params_index: int = 0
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

    def filterLogits(self, logits: Logits) -> Logits:
        if not self.state_machine:
            cl.printCyan(f"SET STATE {self.state}")
            self.state_machine = self.states[self.state]()
            self.state_machine.initialize(machine=self)
        return self.state_machine.filterLogits(self.chunk, logits)

    def initialize(self, position: PS, prompt: str = ""):
        self.selected_function = ""
        self.current_param = ("", "")
        self.state: MachineState = MS.START
        self.state_machine = None
        self.chunk: str = ""
        self.prompt = prompt
        self.params = []
        self.params_index = 0
        self.position = position

    def isLastParam(self) -> bool:
        return self.params_index == len(self.params) - 1

    def addToken(self, next_token: str) -> None:
        self.chunk += next_token
        assert isinstance(self.state_machine, st.State)
        if self.state_machine.complete(self.chunk):
            self.nextState()

    def nextState(self) -> None:
        match self.state:
            case MS.START:
                self.state = MS.NAME
            case MS.NAME:
                self.setSelectedFunction()
                self.state = MS.PARAMS_START
            case MS.PARAMS_START:
                if len(self.params) == 0:
                    self.state = MS.PARAMS_END
                else:
                    self.state = MS.PARAM_KEY
            case MS.PARAM_KEY:
                self.state = MS(self.params[self.params_index][1])
            case (
                MS.PARAM_STRING
                | MS.PARAM_NUMBER
                | MS.PARAM_BOOLEAN
            ):
                self.params_index += 1
                self.state = (
                    MS.PARAM_KEY
                    if self.params_index < len(self.params)
                    else MS.PARAMS_END
                )
            case MS.PARAMS_END:
                self.state = MS.END
            case MS.END:
                pass

        self.chunk = ""
        self.state_machine = None

    def setSelectedFunction(self) -> None:
        assert isinstance(self.state_machine, st.State)
        func = self.functions[self.state_machine.getIndex()]
        name = func["name"]
        assert isinstance(name, str)
        self.selected_function = name
        self.setParams(func["parameters"])

    def setParams(self, parameters: str | dict[str, Any]) -> None:
        assert isinstance(parameters, dict)
        for k, v in parameters.items():
            assert isinstance(v, dict)
            self.params.append((k, v["type"]))

    def finished(self) -> bool:
        return self.state == MS.END
