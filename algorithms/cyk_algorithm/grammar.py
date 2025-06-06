from typing import List, Set, Dict

class Grammar:
    def __init__(
        self,
        variables: Set[str],
        terminal_symbols: Set[str],
        rules: Dict[str, List[List[str]]],
        start_variable: str,
    ):
        self.variables = variables
        self.terminal_symbols = terminal_symbols
        self.rules = rules
        self.start_variable = start_variable

    def copy(self):
        return Grammar(
            variables=set(self.variables),
            terminal_symbols=set(self.terminal_symbols),
            start_variable=self.start_variable,
            rules={k: [list(r) for r in v] for k, v in self.rules.items()},
        )
