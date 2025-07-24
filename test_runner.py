import yaml
from automata_library import determinize_nfa_from_data

yaml_input = """
states:
  - q0
  - q1
  - q2
alphabet:
  - a
  - b
transitions:
  q0:
    a: [q0, q1]
  q1:
    b: [q2]
  q2: {}
start: q0
final:
  - q2
"""

if __name__ == "__main__":
    nfa_data = yaml.safe_load(yaml_input)
    print("Parsed NFA data:", nfa_data)  # Optional: Debug print
    dfa = determinize_nfa_from_data(nfa_data, output_file="dfa_from_nfa.tex")
