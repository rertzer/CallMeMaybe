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
    answer: str = ""
    prompt_embeddings: list[int] = []
    llm: SLM = SLM() 
    logits: Logits = Logits()
    position:str = "" 

    @model_validator(mode="before")
    @classmethod
    def initializeMachine(cls, data):
        if isinstance(data, dict) and "machine" not in data:
            data["machine"] = JsonMachine(functions = data["functions"])
        return data


    def getResponse(self) -> str:
        return self.prompt

    def getAnswer(self) -> str:
        return self.answer

    def run(self, index: int = 0, position:str=""):
        self.position = position
        prompt = self.inputs[index]["prompt"]
        self.answerPrompt(prompt)


    def answerPrompt(self, prompt: str):
        prompt = prompt.replace('"', '\\"')
        print(f"prompt is: {prompt}")
        self.prompt = build_prompt(self.functions, prompt )
        self.machine.initialize(prompt, self.position)
        # print(f"Prompt: {self.prompt}")
        self.answer = ""
        self.encodePrompt()
        count = 0
        while not self.machine.finished() and count < 92:
            token = self.getNextToken()
            # print(f"{count}, Token id:{token}", end="\t")
            # print(f"|{self.llm.decode([token])}|")
            self.answer += self.llm.decode([token])
            self.prompt_embeddings.append(token)
            count +=1
        self.prompt = self.llm.decode(self.prompt_embeddings)
        print(f"ANSWER: |\n{self.answer}|")

    def encodePrompt(self):
        tensor :torch.Tensor= self.llm.encode(self.prompt)
        prompt_embeddings = tensor.tolist()
        self.prompt_embeddings = prompt_embeddings[0]

    def getNextToken(self) -> int:
        raw_logits = self.llm.get_logits_from_input_ids(self.prompt_embeddings)
        self.logits.setAllLogits(raw_logits)
        self.logits = self.machine.filterLogits(self.logits)
        next_token = self.logits.selectNextToken()
        self.machine.addToken(self.llm.decode([next_token]))
        return next_token
