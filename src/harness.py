import torch
from pydantic import BaseModel
from pydantic import ConfigDict
from llm_sdk import Small_LLM_Model as SLM 
from .logits import Logits

class Harness(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    prompt: str = ""
    prompt_embeddings: list[int] = []
    llm: SLM = SLM() 
    logits: Logits = Logits()

    def getResponse(self) -> str:
        return self.prompt

    def run(self):
        self.encodePrompt()
        for _ in range(442):
            token = self.getNextToken()
            print(self.llm.decode([token]), end="")
            from pydantic import ConfigDict
            self.prompt_embeddings.append(token)
        self.prompt = self.llm.decode(self.prompt_embeddings)

    def encodePrompt(self):
        tensor :torch.Tensor= self.llm.encode(self.prompt)
        prompt_embeddings = tensor.tolist()
        self.prompt_embeddings = prompt_embeddings[0]

    def getNextToken(self) -> int:
        logits = self.llm.get_logits_from_input_ids(self.prompt_embeddings)
        return self.logits.selectNextToken(logits)
