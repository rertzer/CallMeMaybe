from pydantic import BaseModel, field_validator
from llm_sdk import Small_LLM_Model as SLM 

class Harness(BaseModel):
    prompt: str
    llm: SLM = SLM() 

    def getResponse(self) -> str:
        return self.prompt


