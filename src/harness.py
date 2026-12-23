import time
from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field
from pydantic import model_validator
from llm_sdk import Small_LLM_Model as SLM 
from .logits import Logits
from .getdata import InputData
from .getdata import FunctionsData
from .prompt import Prompt 
from .jsonmachine import JsonMachine
from .position import Position as PS

class Harness(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    machine : JsonMachine 
    inputs: InputData
    functions: FunctionsData
    llm: SLM = Field(default_factory=SLM) 
    prompt: Prompt 
    answer_start: int = 0
    logits: Logits = Field(default_factory=Logits)
    position: PS = PS.MIDDLE 
    total_tokens:int = 0
    llm_time:float = 0.0

    @model_validator(mode="before")
    @classmethod
    def initializeMachine(cls, data):
        if isinstance(data, dict):
            data = data.copy()

            functions = data["functions"]
            llm = data.get("llm", SLM())
            data["llm"] = llm
            data.setdefault("machine", JsonMachine(functions=functions))
            data.setdefault(
                "prompt",
                Prompt(llmd=llm, functions=functions)
            )
        return data

    def run(self, index: int = 0, position: PS = PS.MIDDLE):
        self.position = position
        prompt = self.inputs[index]["prompt"]
        self.answerPrompt(prompt)


    def answerPrompt(self, prompt: str):
        self.prompt.setPrompt(prompt)
        self.machine.initialize(self.prompt.getAnswer(), self.position)
        # print(f"Prompt: {self.prompt}")
        count = 0
        while not self.machine.finished() and count < 102:
            token = self.getNextToken()
            print(f"{count}, Token id:{token}", end="\t")
            print(f"|{self.llm.decode([token])}|")
            count +=1
        print(f"ANSWER: |{self.prompt.getAnswer()}|")

    def getNextToken(self) -> int:
        before_llm = time.perf_counter()
        raw_logits = self.llm.get_logits_from_input_ids(self.prompt.embeddings)
        after_llm = time.perf_counter()
        self.llm_time += after_llm - before_llm
        self.logits.setAllLogits(raw_logits)
        self.logits = self.machine.filterLogits(self.logits)
        next_token = self.logits.selectNextToken()
        self.machine.addToken(self.llm.decode([next_token]))
        self.prompt.append(next_token)
        self.total_tokens += 1
        return next_token

    def getStats(self):
        print(f"Number of tokens: {self.total_tokens}")
        print(f"llm time: {self.llm_time: .3f} seconds")
