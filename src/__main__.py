import argparse
import json
import sys
from . import getdata as gd
from .arguments import parse_arguments
from .harness import Harness

# Retrieve Prompt

prompt :str = "You are a very imaginative story teller. Tell a feary tale to my teddy bear Peter.\nThe story: Once upon a time"


files: argparse.Namespace = parse_arguments()


print("Functions definition:", files.functions_definition)
print("Input file:", files.input)
print("Output file:", files.output)


try:
    inputs = gd.get_inputs(files.input)
    functions = gd.get_functions(files.functions_definition)

    print(inputs)
    print (functions)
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


# Init Harness
# print(prompt)
# transfer file content to Harness
#harness = Harness(prompt=prompt)
#harness.run()


# print(harness.getResponse())
