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
            if not self.checkString(extended_chunk):
                    logits.all_logits[index] = -math.inf
        return logits

    def checkString(self, chunk:str) ->bool:
        if "\\\"" in chunk:
            return False
        quote = chunk.find("\"")
        if quote != -1:
            return chunk[quote:] == self.patterns[0]
        return True
        # if len(chunk) == 1:
        #     return True 
        # if "\\\"}" in chunk:
        #     return False
        # marrow = chunk[:-2]
        # escaped, quote = self.checkQuote(marrow)
        # if quote:
        #     return False
        # else:
        #     if escaped:
        #         if chunk[-2] == "\"":
        #             return False
        #     else:
        #         return chunk[-2:] is self.patterns[0]
        # return True

    def checkQuote(self, chunk:str) -> tuple[bool, bool]:
        escaped = False
        for c in chunk:
            if escaped:
                escaped = False
            else:
                if c == "\"":
                   return (escaped, True) 
                escaped = c == "\\"
        return (escaped, False)

class FilterNumber(Filter):
    number_machine: NumberMachine = NumberMachine()

    def filter(self, chunk: str, logits: Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = chunk + token
            if not self.number_machine.isNumberPrefix(extended_chunk, self.patterns[0]):
                logits.all_logits[index] = -math.inf
        return logits
