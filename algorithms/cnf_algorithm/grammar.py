from typing import Set, List, Dict

class Grammar:
    def __init__(
        self,
        variables: Set[str],
        terminal_symbols: Set[str],
        rules: Dict[str, List[List[str]]],
        start_variable: str
    ) -> None:
        self.variables: Set[str] = variables
        self.terminal_symbols: Set[str] = terminal_symbols
        self.rules: Dict[str, List[List[str]]] = rules
        self.start_variable: str = start_variable

    def copy(self) -> "Grammar":
        return Grammar(
            variables=set(self.variables),
            terminal_symbols=set(self.terminal_symbols),
            start_variable=self.start_variable,
            rules={k: [list(r) for r in v] for k, v in self.rules.items()}
        )
