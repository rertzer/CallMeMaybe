from typing import Any
from pydantic import BaseModel
from pydantic import model_serializer

type FuncParams = list[tuple[str, str]]


class Function(BaseModel):
    name: str = ""
    description: str = ""
    parameters: FuncParams = []
    returns: str = ""
    param_index: int = 0

    @model_serializer
    def serialize_model(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.serialize_params(),
            "returns": {"type": self.returns},
        }

    def serialize_params(self) -> dict[str, Any]:
        params: dict[str, Any] = {}
        for param in self.parameters:
            params[param[0]] = {"type": param[1]}
        return params

    def get_parameter(self) -> tuple[str, str]:
        if self.parameters:
            return self.parameters[self.param_index]
        else:
            return ("", "")

    def next_param(self) -> None:
        self.param_index += 1

    def reset(self) -> None:
        self.param_index = 0

    def is_last_parameter(self) -> bool:
        return self.param_index == len(self.parameters) - 1
