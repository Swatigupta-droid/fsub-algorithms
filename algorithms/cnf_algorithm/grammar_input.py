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

            def validate_field(key, expected_type):
                if key not in data:
                    raise ValueError(f"Missing required field: '{key}'")
                if not isinstance(data[key], expected_type):
                    raise ValueError(f"'{key}' must be {expected_type.__name__}")
                return data[key]

            start = str(validate_field('start', (str, int))).strip()
            raw_rules = validate_field('rules', dict)

            rules = {}
            variables = set()
            terminals = set()

            for var, productions in raw_rules.items():
                var = str(var).strip()
                if not var.isalpha() or not var.isupper():
                    raise ValueError(f"Invalid variable '{var}': must be all uppercase letters")

                variables.add(var)

                if not isinstance(productions, list):
                    raise ValueError(f"Productions for '{var}' must be a list")

                rules[var] = set()
                for prod in productions:
                    prod = str(prod).strip()

                    for symbol in prod:
                        if symbol == 'ε':
                            continue
                        elif symbol.isupper():
                            if not symbol.isalpha():
                                raise ValueError(f"Invalid variable symbol '{symbol}' in production '{var} → {prod}'")
                            variables.add(symbol)
                        elif symbol.islower() or symbol.isdigit():
                            terminals.add(symbol)
                        else:
                            raise ValueError(f"Invalid symbol '{symbol}' in production '{var} → {prod}'")

                    rules[var].add(prod)

            # Final validation pass for terminals and variables
            for v in variables:
                if not v.isalpha() or not v.isupper():
                    raise ValueError(f"Invalid variable '{v}': must be all uppercase letters")

            for t in terminals:
                if not (t.islower() or t.isdigit()):
                    raise ValueError(f"Invalid terminal '{t}': must be lowercase or a digit")

            if start not in variables:
                raise ValueError(f"Start symbol '{start}' not found among rule heads")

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
