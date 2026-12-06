import math
import random
from pydantic import BaseModel, Field
from .getdata import get_data_json


  

def decode(token: str) -> str:
   

    unicode_to_byte = {
    'Ā': 0, 'ā': 1, 'Ă': 2, 'ă': 3, 'Ą': 4, 'ą': 5,
    'Ć': 6, 'ć': 7, 'Ĉ': 8, 'ĉ': 9, 'Ċ': 10, 'ċ': 11,
    'Č': 12, 'č': 13, 'Ď': 14, 'ď': 15, 'Đ': 16, 'đ': 17,
    'Ē': 18, 'ē': 19, 'Ĕ': 20, 'ĕ': 21, 'Ė': 22, 'ė': 23,
    'Ę': 24, 'ę': 25, 'Ě': 26, 'ě': 27, 'Ĝ': 28, 'ĝ': 29,
    'Ğ': 30, 'ğ': 31, 'Ġ': 32,

    '!': 33, '"': 34, '#': 35, '$': 36, '%': 37, '&': 38,
    "'": 39, '(': 40, ')': 41, '*': 42, '+': 43, ',': 44,
    '-': 45, '.': 46, '/': 47, '0': 48, '1': 49, '2': 50,
    '3': 51, '4': 52, '5': 53, '6': 54, '7': 55, '8': 56,
    '9': 57, ':': 58, ';': 59, '<': 60, '=': 61, '>': 62,
    '?': 63, '@': 64, 'A': 65, 'B': 66, 'C': 67, 'D': 68,
    'E': 69, 'F': 70, 'G': 71, 'H': 72, 'I': 73, 'J': 74,
    'K': 75, 'L': 76, 'M': 77, 'N': 78, 'O': 79, 'P': 80,
    'Q': 81, 'R': 82, 'S': 83, 'T': 84, 'U': 85, 'V': 86,
    'W': 87, 'X': 88, 'Y': 89, 'Z': 90, '[': 91, '\\': 92,
    ']': 93, '^': 94, '_': 95, '`': 96, 'a': 97, 'b': 98,
    'c': 99, 'd': 100, 'e': 101, 'f': 102, 'g': 103,
    'h': 104, 'i': 105, 'j': 106, 'k': 107, 'l': 108,
    'm': 109, 'n': 110, 'o': 111, 'p': 112, 'q': 113,
    'r': 114, 's': 115, 't': 116, 'u': 117, 'v': 118,
    'w': 119, 'x': 120, 'y': 121, 'z': 122, '{': 123,
    '|': 124, '}': 125, '~': 126,

    'ġ': 127, 'Ģ': 128, 'ģ': 129, 'Ĥ': 130, 'ĥ': 131,
    'Ħ': 132, 'ħ': 133, 'Ĩ': 134, 'ĩ': 135, 'Ī': 136,
    'ī': 137, 'Ĭ': 138, 'ĭ': 139, 'Į': 140, 'į': 141,
    'İ': 142, 'ı': 143, 'Ĳ': 144, 'ĳ': 145, 'Ĵ': 146,
    'ĵ': 147, 'Ķ': 148, 'ķ': 149, 'ĸ': 150, 'Ĺ': 151,
    'ĺ': 152, 'Ļ': 153, 'ļ': 154, 'Ľ': 155, 'ľ': 156,
    'Ŀ': 157, 'ŀ': 158, 'Ł': 159, 'ł': 160,

    '¡': 161, '¢': 162, '£': 163, '¤': 164, '¥': 165,
    '¦': 166, '§': 167, '¨': 168, '©': 169, 'ª': 170,
    '«': 171, '¬': 172,

    'Ń': 173, '®': 174, '¯': 175, '°': 176, '±': 177,
    '²': 178, '³': 179, '´': 180, 'µ': 181, '¶': 182,
    '·': 183, '¸': 184, '¹': 185, 'º': 186, '»': 187,
    '¼': 188, '½': 189, '¾': 190, '¿': 191, 'À': 192,
    'Á': 193, 'Â': 194, 'Ã': 195, 'Ä': 196, 'Å': 197,
    'Æ': 198, 'Ç': 199, 'È': 200, 'É': 201, 'Ê': 202,
    'Ë': 203, 'Ì': 204, 'Í': 205, 'Î': 206, 'Ï': 207,
    'Ð': 208, 'Ñ': 209, 'Ò': 210, 'Ó': 211, 'Ô': 212,
    'Õ': 213, 'Ö': 214, '×': 215, 'Ø': 216, 'Ù': 217,
    'Ú': 218, 'Û': 219, 'Ü': 220, 'Ý': 221, 'Þ': 222,
    'ß': 223, 'à': 224, 'á': 225, 'â': 226, 'ã': 227,
    'ä': 228, 'å': 229, 'æ': 230, 'ç': 231, 'è': 232,
    'é': 233, 'ê': 234, 'ë': 235, 'ì': 236, 'í': 237,
    'î': 238, 'ï': 239, 'ð': 240, 'ñ': 241, 'ò': 242,
    'ó': 243, 'ô': 244, 'õ': 245, 'ö': 246, '÷': 247,
    'ø': 248, 'ù': 249, 'ú': 250, 'û': 251, 'ü': 252,
    'ý': 253, 'þ': 254, 'ÿ': 255
    }

    token = "".join([chr(unicode_to_byte[b]) for b in token])
    return token

def set_vocab()->list[str]:
    vocab = get_data_json("vocab.json")
    tokens = ["" for _ in range(len(vocab))] 
    for token, index in vocab.items():
        token = decode(token)
        tokens[index] = token 

    return tokens 
 
class Logits(BaseModel):
    all_logits: list[float] = []
    vocab: list[str] = Field(default_factory=set_vocab)
    top_k: list[tuple[int, float]] = [] 
    K: int = 6
    TOKEN_INDEX : int = 0 
    TOKEN_VALUE:  int = 1

    def setAllLogits(self, logits: list[float]) -> None:
        self.all_logits = logits[:len(self.vocab)]
        print("all logits: ", len(self.all_logits))

    def selectNextToken(self) -> int:
        self.softmax()
        return self.pickNextToken()

    def selectTopKToken(self) ->int:
        top_k = self.getTopKLogits()
        top_k = self.Ksoftmax(top_k)
        return self.pickNextTopKToken(top_k)

    def getTopKLogits(self)->list[tuple[int, float]]:
        top_k: list[tuple[int, float]] = [(-1, -math.inf)] * self.K
        min_index  = 0

        for index, value in enumerate(self.all_logits):
            if top_k[min_index][self.TOKEN_VALUE] < value:
                top_k[min_index] = (index, value)
                min_index = self.resetMinIndex(top_k)
        return top_k

    def resetMinIndex(self, top_k: list[tuple[int, float]]) -> int:
        min_val = math.inf
        min_index = -1
        for index, item in enumerate(top_k):
            if item[self.TOKEN_VALUE] < min_val:
                min_val = item[self.TOKEN_VALUE] 
                min_index = index
        return min_index

    def softmax(self):
        norm_factor = sum(self.soft_exp(x) for x in self.all_logits)
        for index, value in enumerate(self.all_logits):
            toto = False
            if value != - math.inf:
                print(index, value, end= " ")
                toto = True
            self.all_logits[index] = self.soft_exp(value)/ norm_factor
            if toto:
                print(index, self.all_logits[index])

    def soft_exp(self, logit) -> float:
        TEMP = 1
        return math.exp(logit / TEMP)

    def Ksoftmax(self, logits: list[tuple[int, float]]) -> list[tuple[int, float]]:
        norm_factor = sum([self.Ksoft_exp(x) for x in logits]) 
        return [(x[0], self.Ksoft_exp(x)/norm_factor) for x in logits]

    def Ksoft_exp(self, logit : tuple[int, float]) -> float:
        TEMP = 1
        return math.exp(logit[self.TOKEN_VALUE]/ TEMP)

    def pickNextTopKToken(self, top_k: list[tuple[int, float]]) -> int:
        happy_number = random.random()
        cumul = 0

        for item in top_k:
            cumul += item[self.TOKEN_VALUE]
            if cumul > happy_number:
                return item[self.TOKEN_INDEX] 
        return -1

    def pickNextToken(self) -> int:
        happy_number = random.random()
        cumul = 0

        for index, logit in enumerate(self.all_logits):
            cumul += logit 
            if cumul > happy_number:
                print(f"Happy: {happy_number}, cumul: {cumul}, Returned index: {index}")
                return index 
        return -1

