from typing import TYPE_CHECKING
from pydantic import BaseModel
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
    def initialize(self, machine: JsonMachine) -> None:
        pass

    def filter_logits(self, chunk: str, logits: Logits) -> Logits:
        assert isinstance(self.filter, ft.Filter)
        return self.filter.filter(chunk, logits)

    def complete(self, chunk: str) -> bool:
        if chunk == self.patterns[0]:
            print(f"COMPLETE|{chunk}|{self.patterns[0]}|")
        return chunk == self.patterns[0]

    def get_index(self) -> int:
        return -1


class StateStart(State):
    def initialize(self, machine: JsonMachine) -> None:
        self.position = machine.position
        self.set_pattern(machine.prompt)
        self.filter = ft.Filter(patterns=self.patterns)

    def set_pattern(self, prompt: str) -> None:
        pattern = f'\t{{\n\t\t"prompt": "{prompt}",\n\t\t"name": '
        if self.position == PS.FIRST:
            pattern = "[\n" + pattern
        self.patterns = [pattern]


class StateNameValue(State):
    index: int = -1

    def initialize(self, machine: JsonMachine) -> None:
        self.patterns = [f'"{func.name}",\n' for func in machine.functions]
        self.filter = ft.Filter(patterns=self.patterns)

    def complete(self, chunk: str) -> bool:
        for i, pattern in enumerate(self.patterns):
            if chunk == pattern:
                self.index = i
                return True
        return False

    def get_index(self) -> int:
        return self.index


class StateParamsStart(State):
    def initialize(self, machine: JsonMachine) -> None:
        self.patterns = ['\t\t"parameters": {']
        self.filter = ft.Filter(patterns=self.patterns)


class StateParamKey(State):
    index: int = -1

    def initialize(self, machine: JsonMachine) -> None:
        if machine.selected_function:
            self.index = machine.selected_function.param_index
            param = machine.selected_function.parameters[self.index]
            pattern = f'"{param[0]}": '
            if param[1] == "string":
                pattern += '"'
            self.patterns = [pattern]
            self.filter = ft.Filter(patterns=self.patterns)

    def get_index(self) -> int:
        return self.index


class StateParamValueNumber(State):
    def initialize(self, machine: JsonMachine) -> None:
        stops = self.get_stop(machine.is_last_param())
        self.filter = ft.FilterNumber.create(patterns=stops)

    def get_stop(self, last: bool) -> list[str]:
        stop = ", "
        if last:
            stop = "}\n"
        return [stop]

    def complete(self, chunk: str) -> bool:
        assert isinstance(self.filter, ft.Filter)
        return self.filter.complete(chunk)


class StateParamValueString(State):
    def initialize(self, machine: JsonMachine) -> None:
        stops = self.getStop(machine.is_last_param())
        self.filter = ft.FilterString(patterns=stops)

    def getStop(self, last: bool) -> list[str]:
        stop = '", '
        if last:
            stop = '"}\n'
        return [stop]

    def complete(self, chunk: str) -> bool:
        assert isinstance(self.filter, ft.Filter)
        return self.filter.complete(chunk)


class StateParamValueBoolean(State):
    def initialize(self, machine: JsonMachine) -> None:
        stop = self.getStop(machine.is_last_param())
        self.patterns = ["true" + stop, "false" + stop]
        self.filter = ft.Filter(patterns=self.patterns)

    def getStop(self, last: bool) -> str:
        stop = ", "
        if last:
            stop = "}\n"
        return stop

    def complete(self, chunk: str) -> bool:
        for pattern in self.patterns:
            if chunk == pattern:
                return True
        return False


class StateParamsEnd(State):
    def initialize(self, machine: JsonMachine) -> None:
        self.set_patterns(machine)
        self.filter = ft.Filter(patterns=self.patterns)

    def set_patterns(self, machine: JsonMachine) -> None:
        pattern = "\t},\n"
        if machine.position == PS.LAST:
            pattern = "\t}\n]\n"
        if (
            machine.selected_function
            and len(machine.selected_function.parameters) == 0
        ):
            pattern = "}\n" + pattern
        self.patterns = [pattern]
