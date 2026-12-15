from pydantic import BaseModel
from pydantic import ConfigDict
from enum import Enum


class NumberStatus(Enum):
    SIGN = "SIGN"
    FIRST_INTEGER = "FIRST_INTEGER"
    INTEGER = "INTEGER"
    DOT = "DOT"
    FRACTIONAL = "FRACTIONAL"
    STOP = "STOP"
    ERROR = "ERROR"
    FINISHED = "FINISHED"

NS = NumberStatus

class NumberMachine(BaseModel):
    current: str = ""
    stop:str = ""
    stop_index: int = 0
    status : NumberStatus = NS.SIGN

    def initialize(self):
        self.current = ""
        self.stop = ""
        self.status = NS.SIGN

    def isNumberPrefix(self, chunk:str, stop:str)-> bool:
        self.proceed(chunk, stop)
        return self.status != NS.ERROR 

    def isNumber(self, chunk:str, stop:str)->bool:
        self.proceed(chunk, stop)
        return self.status == NS.FINISHED

    def proceed(self, chunk:str, stop:str):
        self.stop = stop
        self.status = NS.SIGN
        self.current = chunk
        while self.status != NS.ERROR and self.current:
            proceed = {
                    NS.SIGN : self.proceedSign,
                    NS.FIRST_INTEGER  : self.proceedFirstInteger,
                    NS.INTEGER  : self.proceedInteger,
                    NS.DOT : self.proceedDot,
                    NS.FRACTIONAL : self.proceedFractional,
                    NS.STOP : self.proceedStop,
                    }
            item = self.current[0]
            self.current = self.current[1:]
            proceed[self.status](item)


    def proceedSign(self, item:str):
        if item == "-":
            self.status = NS.FIRST_INTEGER
        elif item.isdigit():
            self.status = NS.INTEGER
        else:
            self.status = NS.ERROR

    def proceedFirstInteger(self, item:str):
        if item.isdigit():
            self.status = NS.INTEGER
        else:
            self.status = NS.ERROR

    def proceedInteger(self, item:str):
        if item == ".":
            self.status = NS.DOT
        elif item == self.stop and not self.current:
            self.status = NS.FINISHED
        elif not item.isdigit():
            self.status = NS.ERROR

    def proceedDot(self, item:str):
        if item.isdigit():
            self.status = NS.FRACTIONAL
        else:
            self.status = NS.ERROR
    
    def proceedFractional(self, item:str):
        if item == self.stop[0]:
            self.status = NS.STOP
            self.proceedStop(item) 
        elif not item.isdigit():
            self.status = NS.ERROR

    def proceedStop(self, item:str):
        if not self.stop:
            self.status = NS.ERROR
        elif item == self.stop[0]:
            if len(self.stop) == 1 and not self.current:
                self.status = NS.FINISHED
            else:
                self.stop = self.stop[1:]
        else:
            self.status = NS.ERROR
