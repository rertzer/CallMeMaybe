import argparse
import json
import sys
from . import getdata as gd
from .arguments import parse_arguments
from .harness import Harness


files: argparse.Namespace = parse_arguments()


print("Functions definition:", files.functions_definition)
print("Input file:", files.input)
print("Output file:", files.output)

output = "[\n"


try:
    inputs = gd.get_inputs(files.input)
    functions = gd.get_functions(files.functions_definition)

    harness = Harness(inputs=inputs, functions=functions)
    strings = (2,3,4,5,8,9,10)
    for index in (8,): #range(len(inputs)):
        harness.run(index, last= index == len(inputs) -1)
        output += harness.getResponse()
           
    # print(f"OUTPUT |{output}|")
        # print(harness.getResponse())
except (
    FileNotFoundError,
    PermissionError,
    UnicodeDecodeError,
    ValueError,
    KeyError,
    json.JSONDecodeError,
) as e:
    print(f"Error : {e}", file=sys.stderr)
    sys.exit(1)


