import math
from pydantic import BaseModel
from pydantic import model_validator
from concurrent.futures import ProcessPoolExecutor
from .logits import Logits
from .numbermachine import NumberMachine

_worker_machine = None
_stop = "" 
_stop_len = 0
_chunk = ""

def init_number_worker(machine, chunk):
    global _worker_machine
    global _chunk
    _worker_machine = machine
    _chunk = chunk

def init_string_worker(chunk, stop):
    global _chunk
    global _stop
    global _stop_len
 
    _chunk = chunk
    _stop = stop
    _stop_len = len(stop)

def process_number_logit(item: tuple[str, int]):
    token, value = item
    extended_chunk = _chunk + token
    if not _worker_machine.isNumberPrefix(extended_chunk):
        value = -math.inf 
    return value


class Filter(BaseModel):
    patterns : list[str]
    chunk: str = ""
    logits: Logits |None = None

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
    stop_len :int = 0

    def filter(self, chunk: str, logits: Logits)->Logits:
        self.stop_len = len(self.patterns[0])
        print(f"FILTER STRING, stop:|{self.patterns[0]}|")
        for index, token in enumerate(logits.vocab):
            extended_chunk = chunk + token
            if not self.checkString(extended_chunk):
                    logits.all_logits[index] = -math.inf
        return logits

    def checkString(self, chunk:str) ->bool:
        quote_pos = chunk.find("\"")
        if quote_pos == -1:
            return True
        if "\\\"" in chunk:
            return False
        after_quote = len(chunk) - quote_pos - 1 
        if  after_quote > self.stop_len:
            return False
        else:
            for i, c in enumerate(chunk[quote_pos]):
                if self.patterns[0][i] != c:
                    return False
        return True
        

    def complete(self,chunk:str)-> bool:
        stop_len = len(self.patterns[0])
        return len(chunk)>= stop_len and chunk[-stop_len:] ==  self.patterns[0]

class FilterNumber(Filter):
    number_machine: NumberMachine

    @model_validator(mode="before")
    @classmethod
    def initializeMachine(cls, data):
        if isinstance(data, dict) and "" not in data:
            data["number_machine"] = NumberMachine(stop = data["patterns"][0])
        return data

    def filter(self, chunk: str, logits: Logits)->Logits:
        self.chunk = chunk
        self.logits = logits
        
        results = None
        with ProcessPoolExecutor(max_workers= 6,
                                 initializer=init_number_worker,
                                 initargs=(self.number_machine,self.chunk)
                                 ) as executor:
            results = executor.map(
            process_number_logit,
            zip(logits.vocab, logits.all_logits),
            chunksize=1000)
        self.logits.all_logits = list(results)
        return self.logits 


        # for index, token in enumerate(logits.vocab):
        #     extended_chunk = chunk + token
        #     if not self.number_machine.isNumberPrefix(extended_chunk):
        #         logits.all_logits[index] = -math.inf
        # return self.logits

  


    def complete(self, chunk):
        return self.number_machine.isNumber(chunk)
