import json
from typing import Any
from typing import TypeGuard
from typing import cast
from .function import Function

type InputData = list[dict[str, str]]
type FuncData = dict[str, str | dict[str, Any]]
type FunctionsData = list[Function]



def is_list_of_dicts(data: object) -> TypeGuard[list[dict[str, Any]]]:
    if not isinstance(data, list):
        return False
    items = cast(list[object], data)

    for item in items:
        if not isinstance(item, dict):
            return False
    return True


def is_vocab_dict(data: object) -> TypeGuard[dict[str, int]]:
    if not isinstance(data, dict):
        return False
    items = cast(dict[object, object], data)

    for k, v in items.items():
        if not isinstance(k, str) or not isinstance(v, int):
            return False
    return True


def get_data_json(file_name: str) -> list[dict[str, Any]]:
    with open(file_name, "r") as f:
        data = json.load(f)
        if not is_list_of_dicts(data):
            raise ValueError("Invalid json file format")

    return data


def get_vocab_json(file_name: str) -> dict[str, int]:
    with open(file_name, "r") as f:
        data = json.load(f)
        if not is_vocab_dict(data):
            raise ValueError("Invalid vocab json file format")

    return data


def get_inputs(filename: str) -> InputData:
    data = get_data_json(filename)
    if not all(
        set(item.keys()) == {"prompt"} and isinstance(item["prompt"], str)
        for item in data
    ):
        raise ValueError("Invalid input file format")
    return data


def validate_function_item(item: dict[str, Any]) -> bool:

    valid = (
        set(item.keys()) == {"name", "description", "parameters", "returns"}
        and isinstance(item["name"], str)
        and isinstance(item["description"], str)
        and isinstance(item["parameters"], dict)
        and isinstance(item["returns"], dict)
    )
    if valid:
        parameters = cast(dict[str, Any], item["parameters"])
        for param in parameters.values():
            valid = set(param.keys()) == {"type"} and isinstance(
                param["type"], str
            )
            if not valid:
                break
    if valid:
        returns = cast(dict[str, Any], item["returns"])
        valid = set(returns.keys()) == {"type"} and isinstance(
            returns["type"], str
        )
    return valid


def get_functions(filename: str) -> FunctionsData:
    data = get_data_json(filename)
    functions :list[Function] = []
    if not is_list_of_dicts(data):
        raise ValueError("Invalid functions file format")

    if not all(validate_function_item(item) for item in data):
        raise ValueError("Invalid functions definition file format")
    for item in data:
        func = Function()
        func.name = item["name"]
        func.description = item["description"]
        for k, v in item["parameters"].items():
            assert isinstance(v, dict)
            func.parameters.append((k, v["type"]))
        func.returns = item["returns"]["type"]
        functions.append(func)
    return functions 


def save_data(filename: str, data: str) -> None:
    with open(filename, "w") as f:
        f.write(data)
