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

    def complete(self, chunk:str)->bool:
        for  pattern in self.patterns:
            if chunk == pattern:
                return True
        return False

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

    def complete(self,chunk:str)-> bool:
        stop_len = len(self.patterns[0])
        return len(chunk)>= stop_len and chunk[-stop_len:] ==  self.patterns[0]

class FilterNumber(Filter):
    number_machine: NumberMachine = NumberMachine()

    def filter(self, chunk: str, logits: Logits)->Logits:
        for index, token in enumerate(logits.vocab):
            extended_chunk = chunk + token
            if not self.number_machine.isNumberPrefix(extended_chunk, self.patterns[0]):
                logits.all_logits[index] = -math.inf
        return logits

    def complete(self, chunk):
        return self.number_machine.isNumber(chunk, self.patterns[0])
