import yaml
from pathlib import Path
import sys
from typing import Dict, Set, List, Tuple

class CYKParser:
    def __init__(
        self,
        variables: Set[str],
        terminals: Set[str],
        start_variable: str,
        rules: Dict[str, List[List[str]]]
    ):
        self.variables = variables
        self.terminals = terminals
        self.start_variable = start_variable
        self.rules = rules

    @staticmethod
    def parse_input(yaml_text: str) -> Tuple["CYKParser", List[str]]:
        try:
            data = yaml.safe_load(yaml_text)
            if not data:
                raise ValueError("Empty YAML content")

            if "start" not in data or not isinstance(data["start"], str):
                raise ValueError("Missing or invalid 'start' field")
            start = data["start"].strip().upper()

            test_words = data.get("test_words", [])
            if not isinstance(test_words, list):
                raise ValueError("'test_words' must be a list")

            if "rules" not in data or not isinstance(data["rules"], dict):
                raise ValueError("Missing or invalid 'rules' field")

            rules_raw = data["rules"]
            terminals: Set[str] = set()
            variables: Set[str] = set()
            rules: Dict[str, List[List[str]]] = {}

            explicit_vars = {str(v).upper() for v in data.get("variables", [])}
            explicit_terms = {str(t).lower() for t in data.get("terminals", [])}
            use_explicit_sets = bool(explicit_vars or explicit_terms)

            for head, productions in rules_raw.items():
                head = head.strip().upper()
                if not isinstance(productions, list):
                    raise ValueError(f"Productions for '{head}' must be a list")
                rules[head] = []

                for prod in productions:
                    if not isinstance(prod, str):
                        raise ValueError(f"Production '{prod}' must be a string")
                    prod = prod.strip()
                    if prod == "ε":
                        rules[head].append(["ε"])
                        continue
                    symbols = list(prod)
                    rules[head].append(symbols)

                    for sym in symbols:
                        if sym == "ε":
                            continue
                        if use_explicit_sets:
                            if sym.upper() in explicit_vars:
                                variables.add(sym.upper())
                            elif sym.lower() in explicit_terms:
                                terminals.add(sym.lower())
                        else:
                            if sym.isalpha():
                                if sym.isupper():
                                    variables.add(sym)
                                else:
                                    terminals.add(sym)
                            elif sym.isdigit():
                                terminals.add(sym)
                            else:
                                raise ValueError(f"Invalid symbol '{sym}'")

                variables.add(head)

            if start not in variables:
                raise ValueError(f"Start variable '{start}' not found in rule heads")

            return CYKParser(
                variables=variables,
                terminals=terminals,
                start_variable=start,
                rules=rules
            ), test_words

        except yaml.YAMLError as e:
            raise ValueError(f"YAML error: {str(e)}")
        except Exception as e:
            raise ValueError(str(e))
    
    @staticmethod
    def parse_file(filepath: str) -> any:
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Grammar file not found: {filepath}")

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    raise ValueError("Empty grammar file")
                return CYKParser.parse_input(content)
        except UnicodeDecodeError:
            with open(path, 'r', encoding='latin-1') as f:
                return CYKParser.parse_input(f.read())

    

    def __str__(self):
        lines = [
            f"Start: {self.start_variable}",
            f"Variables: {sorted(self.variables)}",
            f"Terminals: {sorted(self.terminals)}",
            "Rules:"
        ]
        for var, prods in self.rules.items():
            prod_str = " | ".join("".join(p) if p != ["ε"] else "ε" for p in prods)
            lines.append(f"  {var} → {prod_str}")
        return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cyk_input.py <your_cfg_file.yaml>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"File not found: {sys.argv[1]}")
        sys.exit(1)

    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        cyk_parser, test_words = CYKParser.parse_input(content)
        print("Grammar successfully loaded.\n")
        print(cyk_parser)
        if test_words:
            print("\nTest Words:", test_words)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
