import yaml
from pathlib import Path
import sys
from typing import Dict, Set, List, Union, Any


class GrammarParser:
    @staticmethod
    def show_format() -> None:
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

Optionally, you may define 'variables' and 'terminals' explicitly.

Usage:
python grammar_input.py your_cfg.yaml
""")

    @staticmethod
    def parse_grammar(yaml_text: str) -> Dict[str, Any]:
        try:
            data: Dict[str, Any] = yaml.safe_load(yaml_text)
            if not data:
                raise ValueError("Empty YAML content")

            def validate_field(key: str, expected_type: Union[type, tuple]) -> Any:
                if key not in data:
                    raise ValueError(f"Missing required field: '{key}'")
                if not isinstance(data[key], expected_type):
                    raise ValueError(f"'{key}' must be {expected_type.__name__}")
                return data[key]

            start: str = str(validate_field('start', (str, int))).strip()
            raw_rules: Dict[str, List[str]] = validate_field('rules', dict)

            # Normalize explicitly defined variables/terminals
            explicit_variables: Union[Set[str], None] = None
            explicit_terminals: Union[Set[str], None] = None

            if "variables" in data:
                explicit_variables = {
                    v.upper() if v.isalpha() else v for v in data["variables"]
                }

            if "terminals" in data:
                explicit_terminals = {
                    t.lower() if t.isalpha() else t for t in data["terminals"]
                }

            rules: Dict[str, Set[str]] = {}
            variables: Set[str] = set(explicit_variables) if explicit_variables else set()
            terminals: Set[str] = set(explicit_terminals) if explicit_terminals else set()

            for var, productions in raw_rules.items():
                var = str(var).strip()

                if not explicit_variables and (not var.isalpha() or not var.isupper()):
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
                        if explicit_variables is None and symbol.isupper():
                            variables.add(symbol)
                        elif explicit_terminals is None and (symbol.islower() or symbol.isdigit()):
                            terminals.add(symbol)
                        elif not explicit_variables and not symbol.isupper() and symbol.isalpha():
                            raise ValueError(f"Invalid variable symbol '{symbol}' in production '{var} → {prod}'")
                        elif not explicit_terminals and not (symbol.islower() or symbol.isdigit()):
                            raise ValueError(f"Invalid terminal symbol '{symbol}' in production '{var} → {prod}'")

                    rules[var].add(prod)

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
    def parse_file(filepath: str) -> Dict[str, Any]:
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
