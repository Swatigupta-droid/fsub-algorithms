class Grammar:
    def __init__(self, variables: set, terminal_symbols: set, rules: dict, start_variable: str):
        self.variables = variables
        self.terminal_symbols = terminal_symbols
        self.rules = rules
        self.start_variable = start_variable