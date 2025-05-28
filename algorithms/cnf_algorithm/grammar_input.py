import yaml
from pathlib import Path
import sys
from typing import Dict, Set, List

class GrammarParser:
    @staticmethod
    def show_format():
        print("""
Context-Free Grammar (CFG) Input Format
---------------------------------------
Input any CFG (will be converted to CNF):

variables: [S, A, B]       # Uppercase variables
terminals: [a, b]          # Lowercase terminals  
start: S                   # Start variable
rules:                     # Production rules (any form)
  S:
    - aBc                   # Mixed terminals/variables
    - AB                    # Multiple variables
    - ε                     # Epsilon
  A:
    - aAbb                  # Long productions
    - ε
  B:
    - b

Example Input:
variables: [S, A, B]
terminals: [a, b]
start: S
rules:
  S:
    - aB
    - aSbS
    - ε
  A:
    - aAbb
  B:
    - b

Usage:
python grammar_input.py your_cfg.yaml
""")

    @staticmethod
    def parse_grammar(yaml_text: str) -> Dict[str, Set]:
        """Parse and validate CFG from YAML (pre-CNF conversion)"""
        try:
            data = yaml.safe_load(yaml_text)
            if not data:
                raise ValueError("Empty YAML content")

            # Validation helpers
            def validate_field(key, expected_type):
                if key not in data:
                    raise ValueError(f"Missing required field: '{key}'")
                if not isinstance(data[key], expected_type):
                    raise ValueError(f"'{key}' must be {expected_type.__name__}")
                return data[key]

            # Process and validate fields
            variables = set(str(v).strip() for v in validate_field('variables', list))
            terminals = set(str(t).strip() for t in validate_field('terminals', list))
            start = str(validate_field('start', (str, int))).strip()
            raw_rules = validate_field('rules', dict)

            # Symbol validation
            for var in variables:
                if not var.isupper():
                    raise ValueError(f"Variable '{var}' must be uppercase")
                if var in terminals:
                    raise ValueError(f"Symbol '{var}' declared as both variable and terminal")

            for term in terminals:
                if not (term.islower() or term.isdigit()):
                    raise ValueError(f"Terminal '{term}' must be lowercase/digit")

            # Rule processing
            rules = {}
            for var, productions in raw_rules.items():
                var = str(var).strip()
                if var not in variables:
                    raise ValueError(f"Undefined variable '{var}' in rules")

                if not isinstance(productions, list):
                    raise ValueError(f"Productions for '{var}' must be a list")

                rules[var] = set()
                for prod in productions:
                    prod = str(prod).strip()
                    if prod == 'ε':
                        rules[var].add('')
                        continue

                    for symbol in prod:
                        if symbol not in variables and symbol not in terminals:
                            raise ValueError(f"Undefined symbol '{symbol}' in production '{var} → {prod}'")

                    rules[var].add(prod)

            # Start symbol check
            if start not in variables:
                raise ValueError(f"Start symbol '{start}' not in variables")

            return {
                'variables': variables,
                'terminals': terminals,
                'start': start,
                'rules': rules
            }

        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML: {str(e)}")

    @staticmethod
    def parse_file(filepath: str) -> Dict[str, Set]:
        """Load CFG from YAML file"""
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Grammar file not found: {filepath}")

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    raise ValueError("Empty grammar file")
                return GrammarParser.parse_grammar(content)
        except UnicodeDecodeError:
            with open(path, 'r', encoding='latin-1') as f:
                return GrammarParser.parse_grammar(f.read())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        GrammarParser.show_format()
        sys.exit(0)
    
    if len(sys.argv) > 1:
        try:
            grammar = GrammarParser.parse_file(sys.argv[1])
            print("Successfully loaded CFG:")
            print(f"Variables: {grammar['variables']}")
            print(f"Terminals: {grammar['terminals']}")
            print(f"Start: {grammar['start']}")
            print("Original Rules:")
            for var, prods in grammar['rules'].items():
                print(f"  {var} → {' | '.join(p if p else 'ε' for p in prods)}")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Please provide a YAML file or use -h for help", file=sys.stderr)
        sys.exit(1)