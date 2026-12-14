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

output = ""


try:
    inputs = gd.get_inputs(files.input)
    functions = gd.get_functions(files.functions_definition)

    harness = Harness(inputs=inputs, functions=functions)
    strings = (2,3,4,5,8,9,10)
    for index in range(len(inputs)):
        position = "middle"
        if index == 0:
           position = "first"
        elif index == len(inputs) -1:
           position = "last"
        harness.run(index, position=position )
        output += harness.getAnswer()

    gd.save_data(files.output, output)   
    # print(f"OUTPUT |{output}|")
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


