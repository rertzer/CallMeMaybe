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
}},
{{
"prompt": "Sum up 42 and 223?",
"name": "fn_add_numbers",
"parameters": {{"a": 42.0, "b": 223.0}}
}},
{{
"prompt": "Do reverse the string 'coconut'",
"name": "fn_reverse_string",
"parameters": {{"s": "coconut"}}
}},
{{
"prompt": "Greet Gretta",
"name": "fn_greet",
"parameters": {{"name": "Gretta"}}
}},
{{
"prompt": "Substitute the word 'bird' with 'snake' in 'Birds sing silently in the spring'",
"name": "fn_substitute_string_with_regex"
"parameters": {{"source_string": "Birds sing silently in the spring", "regex": "bird", "replacement": "snake"}}
}}



USER PROMPT: {user_prompt}

ANSWER:
"""
    return prompt_form

# STRICT NUMERIC FORMATTING RULES:
#
# Output numbers using the shortest valid JSON numeric representation.
# Never add unnecessary trailing zeros.
# Do not use more than ONE digit after the decimal point.
# If a number is an integer, output it as an integer without a decimal point.
#
# Examples:
#     265 must be written as 265, NOT 265.0 or 265.000000.
#     345 must be written as 345, NOT 345.0 or 345.000000.
#     2.5 must be written as 2.5, NOT 2.50 or 2.500000.
#     2.25 must be written as 2.25.
#
# Never change the numerical value just to satisfy formatting rules.
#
# STRICTLY FORBIDDEN:
# Adding unnecessary decimal zeros.
# Using more than one decimal digit.
# Changing numerical values through rounding.
# Adding explanations or text outside the required JSON output.
