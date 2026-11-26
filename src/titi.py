from llm_sdk import Small_LLM_Model as SLM 
import math
import random as rdm

TOP_NB = 12 

def softmax(element: float, total: float) -> float:
    return temp_exp(element)/total


def temp_exp(nb: float) ->float:
    TEMP = 1 
    return math.exp(nb/TEMP)

def sum_of_exp(elements: list[float]) -> float:
    elementsExp = [temp_exp(e) for e in elements]
    return sum(elementsExp)

def softmax_for_all(logits: list[float]) -> list[float]:
    sums = sum_of_exp(logits)
    soft = [softmax(i, sums) for i in logits]
    return soft

def get_topi(logits: list[float]) -> tuple[list[int], list[float]]:
    top = [-math.inf] * TOP_NB 
    topi = [-1] * TOP_NB 
    si = 0 # Small Index
    for index, value in enumerate(logits) :
        if top[si] < value :
            top[si] = value
            topi[si] = index
            min = math.inf
            for i, val in enumerate(top):
                if val < min :
                    min = val
                    si = i
    # print(f"{softmax_for_all(top)}, sum :{sum(softmax_for_all(top))}")
    return (topi, top)

def get_magic_number(probaList: list[float]) -> int:
    n = rdm.random()
    pre = 0
    for i, val in enumerate(probaList):
        # print(f"index: {i}, pre: {pre}, n: {n}")
        pre += val
        if pre > n:
            return i
    print("OOOPS!")
    return -1


prompt_prefix ="""
You are a helpful and accurate agent.
Your task is to answer the user's questions by calling the appropriate function based on its description with the appropriate parameters in JSON format.
Here the functions and formats you should use:

{
"name": "fn_add_numbers",
"description": "Add two numbers together and return their sum.",
"parameters": {
"a": {
"type": "number"
},
"b": {
"type": "number"
}
},
"returns": {
"type": "number"
}
},
{
"name": "fn_greet",
"description": "Generate a greeting message for a person by name.",
"parameters": {
"name": {
"type": "string"
}
},
"returns": {
"type": "string"
}
},
{
"name": "fn_reverse_string",
"description": "Reverse a string and return the reversed result.",
"parameters": {
"s": {
"type": "string"
}
},
"returns": {
"type": "string"
}
} \
Here exemples of output format you should use:
{
"prompt": "What is the sum of 2 and 3?",
"name": "fn_add_numbers",
"parameters": {"a": 2.0, "b": 3.0}
},
{
"prompt": "Reverse the string 'hello'",
"name": "fn_reverse_string",
"parameters": {"s": "hello"}
}

Here the user prompt you will answer: "What is the sum of 42 and -3?"
Answer:
"""

# "Instructions:\n" \
# "1. Understand the user's question.\n" \
# "2. Answer directly and concisely.\n" \
# "3. For mathematical questions, calculate the answer carefully.\n" \
# "4. Show the calculation when appropriate.\n" \
# "5. Do not invent information.\n" \
# "6. If you do not know the answer, say \"I don't know.\"\n" \
# "7. Use simple and easy-to-understand language.\n\n" \
# "Always provide a clear answer.\n" \
# "User: What is the sum of 2 and 3?\nAssistant: " \

# user_prompt = input("What can I do for you? ")
user_prompt = "What is the sum of 42 and -3?\nAnswer:"
qwen = SLM()
tensor = qwen.encode(prompt_prefix)
tensor = tensor.tolist()
# print(qwen.decode(tensor))
tensor = tensor[0]
# print(qwen.decode(tensor))
# print(tensor)

# print(len(logits))

txt = ""
for t in range(120):

    logits = qwen.get_logits_from_input_ids(tensor)
    topi, top = get_topi(logits)
    txt = qwen.decode(tensor)
    soft = softmax_for_all(top)
    for index, value in zip(topi, soft):
        word = qwen.decode(index)
        #print(f"{word}: {value}") 
    tensor.append(topi[get_magic_number(soft)])

print(txt)

#print (f"max= {max}, max I = {maxi}, plus = {plus}")
# print(logits)

# vocab_path = qwen.get_path_to_vocab_file()
# merges_path = qwen.get_path_to_merges_file()
# tokenizer_path = qwen.get_path_to_tokenizer_file()
# print(f"vocab : '{vocab_path}', merges : '{merges_path}', tomkenizer : '{tokenizer_path}'")
