import torch
import math
import random
from pydantic import BaseModel, field_validator
from pydantic import ConfigDict
from llm_sdk import Small_LLM_Model as SLM 

class Harness(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    prompt: str = "Hello, How are you today?"
    prompt_embeddings: list[int]
    llm: SLM = SLM() 
    K: int = 6

    def getResponse(self) -> str:
        return self.prompt

    def run(self):
        self.encodePrompt()
        for t in range(42):
            token = self.getNextToken()
            self.prompt_embeddings.append(token)
        print(self.llm.decode(self.prompt_embeddings))

    def encodePrompt(self):
        tensor :torch.Tensor= self.llm.encode(self.prompt)
        prompt_embeddings = tensor.tolist()
        prompt_embeddings = prompt_embeddings[0]

    def getNextToken(self) -> int:
        logits = self.llm.get_logits_from_input_ids(self.prompt_embeddings)
        return self.selectNextToken(logits)

    def selectNextToken(self, logits: list[float] ) -> int:
        top_k = self.getTopKLogits(logits)
        top_k = self.softmax(top_k)
        return self.pickNextToken(top_k)

    def getTopKLogits(self, logits:list[float] )->list[tuple[int, float]]:
        top_k: list[tuple[int, float]] = [(-1, -math.inf)] * self.K
        min_index  = 0

        for index, value in enumerate(logits):
            if top_k[min_index][1] < value:
                top_k[min_index] = (index, value)
                min_index = self.resetMinIndex(top_k)
        return top_k

    def resetMinIndex(self, top_k: list[tuple[int, float]]) -> int:
        min_val = math.inf
        min_index = -1
        for index, item in enumerate(top_k):
            if item[1] < min_val:
                min_val = item[1] 
                min_index = index
        return min_index

    def softmax(self, logits: list[tuple[int, float]]) -> list[tuple[int, float]]:
        norm_factor = sum([self.soft_exp(x) for x in logits]) 
        return [(x[0], self.soft_exp(x)/norm_factor) for x in logits]

    def soft_exp(self, logit : tuple[int, float]) -> float:
        TEMP = 1
        return math.exp(logit[1]/ TEMP)

    def pickNextToken(self, top_k: list[tuple[int, float]]) -> int:
        happy_number = random.random()
        cumul = 0

        for item in top_k:
            cumul += item[1]
            if cumul > happy_number:
                return item[0] 
        return -1
