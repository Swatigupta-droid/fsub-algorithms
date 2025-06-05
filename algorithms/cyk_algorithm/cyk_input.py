import yaml
from typing import List, Dict, Set

class CYKParser:
    def __init__(self, grammar: Dict[str, Set[str]], start_symbol: str):
        self.grammar = grammar
        self.start_symbol = start_symbol
        self.reverse_grammar = self._build_reverse_grammar()

    def _build_reverse_grammar(self) -> Dict[str, Set[str]]:
        reverse = {}
        for head, productions in self.grammar.items():
            for prod in productions:
                reverse.setdefault(prod, set()).add(head)
        return reverse

    def parse(self, word: str) -> bool:
        n = len(word)
        table = [[set() for _ in range(n)] for _ in range(n)]

        # Fill the diagonal
        for i in range(n):
            symbol = word[i]
            if symbol in self.reverse_grammar:
                table[i][i] = self.reverse_grammar[symbol]

        # Fill the table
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
    def from_yaml(yaml_text: str) -> tuple:
        data = yaml.safe_load(yaml_text)
        if not data or 'rules' not in data:
            raise ValueError("YAML must contain at least 'rules'")

        raw_rules = data['rules']

        # Derive start symbol from YAML or default to the first key in rules
        start = str(data.get('start') or next(iter(raw_rules)))

        grammar = {}
        for var, prods in raw_rules.items():
            grammar[var] = set(prods)

        test_words = data.get('test_words', [])
        return CYKParser(grammar, start), test_words

if __name__ == "__main__":
    import sys
    from pathlib import Path

    if len(sys.argv) < 2:
        print("Usage: python cyk_parser.py grammar.yaml")
        sys.exit(1)

    filepath = Path(sys.argv[1])
    if not filepath.exists():
        print(f"File not found: {filepath}")
        sys.exit(1)

    with open(filepath, 'r', encoding='utf-8') as f:
        yaml_text = f.read()

    parser, test_words = CYKParser.from_yaml(yaml_text)

    for word in test_words:
        accepted = parser.parse(word)
        print(f"{word}: {'Accepted' if accepted else 'Rejected'}")
