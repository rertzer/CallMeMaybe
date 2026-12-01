import argparse
import sys
from .arguments import parse_arguments
from .harness import Harness

# Retrieve Prompt

prompt :str = "You are a very imaginative story teller. Tell a feary tale to my teddy bear Peter.\nThe story: Once upon a time"


files: argparse.Namespace = parse_arguments()


print("Functions definition:", files.functions_definition)
print("Input file:", files.input)
print("Output file:", files.output)


# Init Harness
# print(prompt)
# transfer file content to Harness
#harness = Harness(prompt=prompt)
#harness.run()


# print(harness.getResponse())
