import json
import sys
from typing import Any

def get_data_json(file_name: str) -> Any:
    try:
        with open(file_name, "r") as f:
            data = json.load(f)
            
    except (
        FileNotFoundError,
        PermissionError,
        UnicodeDecodeError,
        ValueError,
        KeyError,
        json.JSONDecodeError,
    ) as e:
        print(f"Error reading {file_name}: {e}", file=sys.stderr)
        sys.exit(1)
    return data 

def get_inputs(filename:str) -> list[dict[str, str]]:
    data = get_data_json(filename)
    if not isinstance(data, list) or not all(
        isinstance(item, dict)
        and set(item.keys()) == {"prompt"}
        and isinstance(item["prompt"], str)
        for item in data
    ):
        raise ValueError('Invalid JSON format')
    return data
