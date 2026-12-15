import json
from typing import Any

type InputData = list[dict[str, str]]
type FuncData = dict[str, str | dict[str, Any]]
type FunctionsData = list[FuncData]

def get_data_json(file_name: str) -> Any:
    with open(file_name, "r") as f:
        data = json.load(f)
    
    return data 

def get_inputs(filename:str) -> InputData:
    data = get_data_json(filename)
    if not isinstance(data, list) or not all(
        isinstance(item, dict)
        and set(item.keys()) == {"prompt"}
        and isinstance(item["prompt"], str)
        for item in data
    ):
        raise ValueError('Invalid input file format')
    return data

def get_functions(filename:str) -> FunctionsData:
    data = get_data_json(filename)
    if not isinstance(data, list) or not all(
        isinstance(item, dict)
        and set(item.keys()) == {"name", "description", "parameters", "returns"}
        and isinstance(item["name"], str)
        and isinstance(item["description"], str)
        and isinstance(item["parameters"], dict)
        and isinstance(item["returns"], dict)
        and set(item["returns"].keys()) == {"type"}
        and isinstance(item["returns"]["type"], str)
        for item in data
    ):
        raise ValueError('Invalid functions definition file format')
    return data

def save_data(filename: str, data: str)-> None:
    with open(filename, "w") as f:
        f.write(data)
