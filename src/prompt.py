import json
from .getdata import FunctionsData

def build_prompt(functions: FunctionsData, user_prompt: str) ->str:
    
    system_prompt = f"""
    FUNCTIONS:{json.dumps(functions, separators=(",", ":"))}
    PROMPT:{user_prompt}"""
    return  system_prompt 

#
# OUTPUT FORMAT EXAMPLES:
# {{
# "prompt": "What is the sum of 2 and 3?",
# "name": "fn_add_numbers",
# "parameters": {{"a": 2.0, "b": 3.0}}
# }},
# {{
# "prompt": "Reverse the string 'hello'",
# "name": "fn_reverse_string",
# "parameters": {{"s": "hello"}}
# }},
# {{
# "prompt": "Sum up 42 and 223?",
# "name": "fn_add_numbers",
# "parameters": {{"a": 42.0, "b": 223.0}}
# }},
# {{
# "prompt": "Do reverse the string 'coconut'",
# "name": "fn_reverse_string",
# "parameters": {{"s": "coconut"}}
# }},
# {{
# "prompt": "Greet Gretta",
# "name": "fn_greet",
# "parameters": {{"name": "Gretta"}}
# }},





