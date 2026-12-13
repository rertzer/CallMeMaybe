import math
import re
from pydantic import BaseModel
from .logits import Logits
from .numbermachine import NumberMachine

class Filter(BaseModel):
    patterns : list[str]

    def filter(self, chunk: str, logits: Logits)->Logits:
        return self.filterString(chunk, logits) 

    def filterString(self,  chunk:str, logits:Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = chunk + token
            valid = False
            for pattern in self.patterns:
                if self.isPrefix(extended_chunk, pattern):
                    valid = True
                    break
            if not valid:
                logits.all_logits[index] = -math.inf
        return logits

    def isPrefix(self, chunk:str, pattern:str)->bool:
            return chunk == pattern[:len(chunk)] and len(chunk) <= len(pattern)



class FilterString(Filter):

    def filter(self, chunk: str, logits: Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = chunk + token
            # if not re.search(self.patterns[0], extended_chunk):
            if len(extended_chunk) > 2:
                moelle = extended_chunk[0:-2]
                if moelle.find('"') != -1:
                    logits.all_logits[index] = -math.inf
                elif extended_chunk[-2] == '"' and extended_chunk[-1] != self.patterns[0]:
                    # if index < 1000:
                    #     print(f"beurk|{extended_chunk}|")
                    logits.all_logits[index] = -math.inf
        return logits

class FilterNumber(Filter):
    number_machine: NumberMachine = NumberMachine()

    def filter(self, chunk: str, logits: Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = chunk + token
            if not self.number_machine.isNumberPrefix(extended_chunk, self.patterns[0]):
                logits.all_logits[index] = -math.inf
        return logits
