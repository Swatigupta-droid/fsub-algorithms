import yaml
from typing import Dict, Set, List, Tuple, Optional


class CYKParser:
    def __init__(self, grammar: Dict[str, Set[str]], start_symbol: str) -> None:
        self.grammar: Dict[str, Set[str]] = grammar
        self.start_symbol: str = start_symbol
        self.reverse_grammar: Dict[str, Set[str]] = self._build_reverse_grammar()

    def _build_reverse_grammar(self) -> Dict[str, Set[str]]:
        reverse: Dict[str, Set[str]] = {}
        for head, productions in self.grammar.items():
            for prod in productions:
                reverse.setdefault(prod, set()).add(head)
        return reverse

    def parse(self, word: str) -> bool:
        n: int = len(word)
        table: List[List[Set[str]]] = [[set() for _ in range(n)] for _ in range(n)]

        for i in range(n):
            symbol = word[i]
            if symbol in self.reverse_grammar:
                table[i][i] = self.reverse_grammar[symbol]

        for length in range(2, n + 1):
            for i in range(n - length + 1):
                j = i + length - 1
                for k in range(i, j):
                    for b in table[i][k]:
                        for c in table[k + 1][j]:
                            bc = b + c
                            if bc in self.reverse_grammar:
                                table[i][j].update(self.reverse_grammar[bc])

        return self.start_symbol in table[0][n - 1]

    @staticmethod
    def from_yaml(yaml_text: str) -> Tuple["CYKParser", List[str]]:
        data = yaml.safe_load(yaml_text)
        if not data or "rules" not in data:
            raise ValueError("YAML must contain at least 'start' and 'rules'.")

        if "start" not in data:
            raise ValueError("Missing required field: 'start'")

        start: str = str(data["start"]).strip()
        raw_rules: Dict[str, List[str]] = data["rules"]

        # Load and normalize explicitly provided sets
        declared_vars: Optional[Set[str]] = None
        declared_terms: Optional[Set[str]] = None

        if "variables" in data:
            declared_vars = {v.upper() if v.isalpha() else v for v in data["variables"]}

        if "terminals" in data:
            declared_terms = {t.lower() if t.isalpha() else t for t in data["terminals"]}

        grammar: Dict[str, Set[str]] = {}
        variables: Set[str] = set(declared_vars) if declared_vars else set()
        terminals: Set[str] = set(declared_terms) if declared_terms else set()

        for var, prods in raw_rules.items():
            var = str(var).strip()
            if not declared_vars and (not var.isalpha() or not var.isupper()):
                raise ValueError(f"Invalid variable name: '{var}' must be all uppercase.")

            variables.add(var)
            grammar[var] = set()

            for prod in prods:
                prod = str(prod).strip()
                for symbol in prod:
                    if symbol == "ε":
                        continue
                    if declared_vars is None and symbol.isalpha() and symbol.isupper():
                        variables.add(symbol)
                    elif declared_terms is None and (symbol.islower() or symbol.isdigit()):
                        terminals.add(symbol)
                grammar[var].add(prod)

        # Final check: is start in the variable list?
        if start not in variables:
            raise ValueError(f"Start symbol '{start}' not found among variables: {variables}")

        test_words: List[str] = data.get("test_words", [])
        return CYKParser(grammar, start), test_words


# CLI runner
if __name__ == "__main__":
    import sys
    from pathlib import Path

    if len(sys.argv) < 2:
        print("Usage: python cyk_input.py grammar.yaml")
        sys.exit(1)

    filepath = Path(sys.argv[1])
    if not filepath.exists():
        print(f"File not found: {filepath}")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        yaml_text = f.read()

    parser, test_words = CYKParser.from_yaml(yaml_text)

    for word in test_words:
        accepted = parser.parse(word)
        print(f"{word}: {'Accepted' if accepted else 'Rejected'}")
