import argparse


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="My Python program")

    parser.add_argument(
        "--functions_definition",
        type=str,
        required=False,
        default="data/input/functions_definition.json",
        help="Path to the function definition file",
    )
    parser.add_argument(
        "--input",
        type=str,
        required=False,
        default="data/input/function_calling_tests.json",
        help="Path to the input file",
    )
    parser.add_argument(
        "--output",
        type=str,
        required=False,
        default="data/output/function_calling_results.json",
        help="Path to the output file",
    )

    args = parser.parse_args()
    return args
