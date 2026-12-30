import json
from .getdata import FunctionsData
from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import model_validator
from llm_sdk import Small_LLM_Model as SLM
from typing import cast
import torch


class Prompt(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    llm: SLM
    functions: FunctionsData
    system_prompt: str = ""
    prompt: str = ""
    sys_embeddings: list[int] = []
    embeddings: list[int] = []
    answer_start: int = 0

    @model_validator(mode="after")
    def initialize(self) -> "Prompt":
        self.system_prompt = f"""FUNCTIONS:{
            json.dumps(
                [func.model_dump() for func in self.functions],
                separators=(",", ":"),
            )
        }
PROMPT:
"""
        tensor: torch.Tensor = self.llm.encode(self.system_prompt)
        raw_embeddings: list[list[int]] = cast(
            list[list[int]], tensor.tolist()
        )
        prompt_embeddings = raw_embeddings
        self.sys_embeddings = prompt_embeddings[0]
        return self

    def set_prompt(self, prompt: str) -> None:
        self.prompt = prompt.replace('"', '\\"')
        tensor: torch.Tensor = self.llm.encode(prompt)
        self.embeddings = self.sys_embeddings + tensor.tolist()[0]
        self.answer_start = len(self.embeddings)

    def append(self, token: int) -> None:
        self.embeddings.append(token)

    def get_prompt(self) -> str:
        return self.prompt

    def get_answer(self) -> str:
        return (
            self.llm.decode(self.embeddings[self.answer_start :])
            if len(self.embeddings) > self.answer_start
            else ""
        )


#
# OUTPUT FORMAT EXAMPLES:
# {{
# "prompt": "What is the sum of 2 and 3?",
# "name": "fn_add_numbers",
# "parameters": {{"a": 2.0, "b": 3.0}}
# }},
# {{
# "prompt": "Reverse the string 'hello'",
# "name": "fn_reverse_string",
# "parameters": {{"s": "hello"}}
# }},
# {{
# "prompt": "Sum up 42 and 223?",
# "name": "fn_add_numbers",
# "parameters": {{"a": 42.0, "b": 223.0}}
# }},
# {{
# "prompt": "Do reverse the string 'coconut'",
# "name": "fn_reverse_string",
# "parameters": {{"s": "coconut"}}
# }},
# {{
# "prompt": "Greet Gretta",
# "name": "fn_greet",
# "parameters": {{"name": "Gretta"}}
# }},
