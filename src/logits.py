import math
import random
from pydantic import BaseModel, Field


def set_tokens()->list_str:


class Logits(BaseModel):
    all_logits: list[float] = []
    all_tokens: list[str] = Field(default_factory=set_tokens)]
    top_k: list[tuple[int, float]] = [] 
    K: int = 6
    TOKEN_INDEX : int = 0 
    TOKEN_VALUE:  int = 1

    def setAllLogits(self, logits: list[float]) -> None:
        self.all_logits = logits

    def selectNextToken(self, logits: list[float] ) -> int:
        top_k = self.getTopKLogits(logits)
        top_k = self.softmax(top_k)
        return self.pickNextToken(top_k)

    def getTopKLogits(self, logits:list[float] )->list[tuple[int, float]]:
        top_k: list[tuple[int, float]] = [(-1, -math.inf)] * self.K
        min_index  = 0

        for index, value in enumerate(logits):
            if top_k[min_index][self.TOKEN_VALUE] < value:
                top_k[min_index] = (index, value)
                min_index = self.resetMinIndex(top_k)
        return top_k

    def resetMinIndex(self, top_k: list[tuple[int, float]]) -> int:
        min_val = math.inf
        min_index = -1
        for index, item in enumerate(top_k):
            if item[self.TOKEN_VALUE] < min_val:
                min_val = item[self.TOKEN_VALUE] 
                min_index = index
        return min_index

    def softmax(self, logits: list[tuple[int, float]]) -> list[tuple[int, float]]:
        norm_factor = sum([self.soft_exp(x) for x in logits]) 
        return [(x[0], self.soft_exp(x)/norm_factor) for x in logits]

    def soft_exp(self, logit : tuple[int, float]) -> float:
        TEMP = 1
        return math.exp(logit[self.TOKEN_VALUE]/ TEMP)

    def pickNextToken(self, top_k: list[tuple[int, float]]) -> int:
        happy_number = random.random()
        cumul = 0

        for item in top_k:
            cumul += item[self.TOKEN_VALUE]
            if cumul > happy_number:
                return item[self.TOKEN_INDEX] 
        return -1

