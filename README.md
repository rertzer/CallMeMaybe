# CallMeMaybe

## Description

Call Me Maybe is a 42 School project which introduces function calling in Large Language Models.
It implements a system that translates natural language prompts into structured function calls with typed arguments.
Constrained decoding is used to guarantee valid JSON output, achieving near-perfect reliability with a small 0.6B parameter model.

### Summary

This project implements a function calling tool levearging a small LLM, Qwen3-06B, and constrained decoding in order to output JSON formated function calls, given a natural language prompt. Functions are selected from a list which is not hard coded but provided at the same time as the prompts. The LLM not only selects the appropriate function but also extracts the arguments and format them accordingly to their type.

Prompts and Function definitions must be provided as JSON files. The generated function calls are saved in a JSON file.

## How it works

### Initialization

0. System prompt is build based on the functions description and encoded as a token list
   0.5. StateMachine is initialized

### Prompt Encoding

1. Prompt is sent to the Harness
2. The Harness encode the prompt as a list of tokens and merge it with the predefined system prompt

### Generation Loop

3. The tokens are sent to the LLM and raw logits are retrieved.
4. Logits are filtered based on the tokens and the JsonMachine State
5. Softmax function is applied to the logits in order to get a probablility distribution
6. The next token is randomly choosen based on the computed probability distribution
7. The choosen token is append to the tokens list
8. The JsonMachine state is updated accordingly
9. Unless we reached the FINISHED state, the generation loop is repeated.

### Tokenization

To be processed by an LLM, text must first be broken down into smaller units called tokens. A token can range in size from a single character to a complete word. Each token is drawn from a finite vocabulary and is associated with an embedding: a vector of real numbers learned during the model's training. These embeddings provide the numerical representations that allow the LLM to interpret and work with text.

TODO: add example from Salambo.

#### Byte-pair encoding (BPE)

BPE is a data compression algorithm used to create a token vocabulary from a training corpus. It proceed as follow:

1. Start with the base units (characters or bytes).
2. Find the most frequent pair.
3. Add the merged top pair as new token.
4. Repeat untill the desired vocabulary size is reached.

#### Byte Level encoding

Modern LLMs are trained on very large multilingual corpuses which possibly span the whole 172,808 Unicode characters set. That number is already of the size order of our vocabulary and make tokenization impossible. That is why bytes are used as base units instead of characters, leading to a set of only 256 base units.

Now, the problem is that many bytes do not have a printable ASCII or Unicode associated character. GPT-2 tokenizer solve the problem by making a conversion that associates each byte to a printable Unicode character. For example, the bell `\b` is represented by `ć` and the space ` ` by `Ġ`.

### Logits

After unembedding, the model produces numerical scores for each token in the vocabulary, reflecting prediction for the expected next token. Those raw scores are named logits.

In order to select the next token, logits have to be transformed into a probability distribution. This is done by applying the softmax function.

#### Temperature

A parameter, T, named the temperature, allow to alter the probability distribution. A low temperature make the distribution more sharp and favors the highest logits values whereas a high temperature give a smoother distribution and allow more imaginative outputs.

The name temperature comes from statistical mechanics. The softmax function beeing, up to the sign, identical to the Bolzmann distribution (That gives the probablility of a certain state depending on the state's energy and temperature of the system).

$$
softmax(z_i) = \frac{\exp{\frac{z_i}{T}}}{\sum_{j=1}^N \left( \frac{\exp{z_j}}{T}\right)}
$$

with:

- $z_i$ the $i^{th}$ token logit
- $N$ the vocabulary size
- $T$ the temperature

Here we use a temperature of 0.6 in order to get reliable results. A too low temperature results in repetitive soliloquy, a too high in unreliable results.

### Constrained Decoding

Here we want to force the LLM output to follow a given pattern. In order to achive that we can modifiy the logits the LLM outputs. By setting to -∞ the logits corresponding to unwanted tokens we ensure that the softmax function will give them a null probability.

### Qwen

#### Tokens and embeddings

Qwen3-0.6B uses the GPT-2 tokenization method with byte-level BPE. The vocabulary size is around 146,000 characters.
Embeddings are of size 1024 and use BF16 encoding. The same matrix is used for embedding and unembedding (Tie embedding).

- [Qwen3 0.6B](https://huggingface.co/Qwen/Qwen3-0.6B)
- [Qwen3 Technical Report](https://arxiv.org/html/2505.09388v1#bib.bib70)
- [Qwen3 Embeddings](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)

### Coding Rules

The project is written in Python following PEP 8 style guide. It includes type hints (PEP 484) and omments following PEP 257 (Google Style). All classes use pydantic for validation.

Compliance with these rules is checked by the following commands: `flake8` and `mypy --strict`.

Notice that the llm_sdk package, provided by 42, do not necessarily follow those rules.

## Instructions

### Install

The project uses `uv` to install the dependecies. You may specify the install directory by changing the `INSTALL_DIR` variable in the Makefile. Beware that nearly 14 Gb will be required.

Command: `make install`

### Run

Once installed, the project may be run with the following command: `make run`.

By default, the input files are: `data/input/functions_definition.json` for the functions definitions and `data/input/function_calling_tests.json` for the prompts to proceed.
You may modifiy those files on the command line as follow:

```sh
make run ARGS="--inputs path/to/prompts.jon --functions_definition path/to/definitions.json"
```

Outputs are written in `data/output/function_calling.results.json`

### Json File Formats

#### Inputs File

The input file (by default `data/input/function_calling_tests.json`) contains the prompt the program will proceed.

Example:

```json
[
  {
    "prompt": "What is the sum of 2 and 3?"
  },
  {
    "prompt": "What is the sum of 265 and 345?"
  },
  {
    "prompt": "Greet shrek"
  },
  {
    "prompt": "Greet john"
  }
]
```

#### Functions Definition File

The function definition file (by default `data/input/functions_definitins.json`) describes the functions your system can call. For each function, it indicates:

- The function name
- A description
- The arguments names and types
- The return type

Example:

```json
[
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
  }
]
```

#### Output File

The function calls generated by the program are stored in `data/output/function_calling_results.json`.

Example:

```json
[
  {
    "prompt": "What is the sum of 2 and 3?",
    "name": "fn_add_numbers",
    "parameters": { "a": 2.0, "b": 3.0 }
  },
  {
    "prompt": "Reverse the string 'hello'",
    "name": "fn_reverse_string",
    "parameters": { "s": "hello" }
  }
]
```

### Debug, Clean and Lint

For debug mode, use `make debug`.

Caches may be cleand with `make clean`

Linter can be run with `make lint` or `make lint-strict`

## Resources

### Courses

- [Bye-Pair Encoding tokenization](https://huggingface.co/learn/llm-course/chapter6/5)

### Lectures on LLM

- [Neural Networks by 3Blue1Brown](https://www.youtube.com/watch?v=aircAruvnKk&list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi)
- [Stanford Univeristy, Transformers & LLMs (Autumn 2026)](https://www.youtube.com/watch?v=114i2Kz-LZA&list=PLakGfbKCei80)

### Python Packages

- [`typing`: W3School](https://www.w3schools.com/python/ref_module_typing.asp)
- [`pydantic`: Geeks4Geeks](https://www.geeksforgeeks.org/python/introduction-to-python-pydantic-library/)
- [`uv`: datacamp](https://www.datacamp.com/tutorial/python-uv)
