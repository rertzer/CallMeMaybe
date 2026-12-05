import torch
from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import model_validator
from llm_sdk import Small_LLM_Model as SLM 
from .logits import Logits
from .getdata import InputData
from .getdata import FunctionsData
from .prompt import build_prompt
from .jsonmachine import JsonMachine

class Harness(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    machine : JsonMachine 
    inputs: InputData
    functions: FunctionsData
    prompt: str = "Tell Me a Tale full of Death and Furry"
    prompt_embeddings: list[int] = []
    llm: SLM = SLM() 
    logits: Logits = Logits()

    @model_validator(mode="before")
    @classmethod
    def initializeMachine(cls, data):
        if isinstance(data, dict) and "machine" not in data:
            data["machine"] = JsonMachine(functions = data["functions"])
        return data


    def getResponse(self) -> str:
        return self.prompt

    def run(self):
        self.prompt = build_prompt(self.functions, self.inputs[1]["prompt"])
        print(f"Prompt: {self.prompt}")
        self.encodePrompt()
        for _ in range(2):
            token = self.getNextToken()
            print(f"Token id:{token}")
            print(self.llm.decode([token]), end="")
            self.prompt_embeddings.append(token)
        self.prompt = self.llm.decode(self.prompt_embeddings)

    def encodePrompt(self):
        tensor :torch.Tensor= self.llm.encode(self.prompt)
        prompt_embeddings = tensor.tolist()
        self.prompt_embeddings = prompt_embeddings[0]

    def getNextToken(self) -> int:
        raw_logits = self.llm.get_logits_from_input_ids(self.prompt_embeddings)
        self.logits.setAllLogits(raw_logits)
        self.logits = self.machine.filterLogits(self.logits)
        return self.logits.selectNextToken()
