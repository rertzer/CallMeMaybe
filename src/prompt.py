import json
from .getdata import FunctionsData

def build_prompt(functions: FunctionsData, user_prompt: str) ->str:
    prompt_form : str = \
    f"""
You are a helpful and accurate agent.
Your task is to answer the user's questions by calling the appropriate function based on its description with the appropriate parameters in JSON format.
FUNCTIONS: {json.dumps(functions)}

OUTPUT FORMAT EXAMPLES:
{{
"prompt": "What is the sum of 2 and 3?",
"name": "fn_add_numbers",
"parameters": {{"a": 2.0, "b": 3.0}}
}},
{{
"prompt": "Reverse the string 'hello'",
"name": "fn_reverse_string",
"parameters": {{"s": "hello"}}
}}

USER PROMPT: {user_prompt}

ANSWER:
"""
    return prompt_form
