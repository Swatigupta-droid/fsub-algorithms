from minimization_algorithm import *
from pathlib import Path
import sys

# Example usage of minimization_algorithm module as a library

# finding the input file

input_folder = Path("input\minimization")

yaml_files = list(input_folder.glob("*.yaml"))

if not yaml_files:
    print("No YAML files found in the 'input' directory.")
    sys.exit(1)

yaml_path = yaml_files[0]

#parsing the input

dfa_data = DFAParser.parse_file(yaml_path)

dfa = DFA(
    states=dfa_data['states'],
    alphabet=dfa_data['alphabet'],
    transitions=dfa_data['transitions'],
    start_state=dfa_data['start'],
    final_states=dfa_data['final']
)

#exporting the latex output

export_minimization_to_latex(dfa)
