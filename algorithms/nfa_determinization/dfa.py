from typing import Set, Dict

class DFA:
    states: Set[str]
    alphabet: Set[str]
    transitions: Dict[str, Dict[str, str]]
    start_state: str
    final_states: Set[str]

    def __init__(
        self,
        states: Set[str],
        alphabet: Set[str],
        transitions: Dict[str, Dict[str, str]],
        start_state: str,
        final_states: Set[str]
    ) -> None:
        self.states = states
        self.alphabet = alphabet
        self.transitions = transitions
        self.start_state = start_state
        self.final_states = final_states

    def __str__(self) -> str:
        lines = []
        lines.append(f"States: {sorted(self.states)}")
        lines.append(f"Alphabet: {sorted(self.alphabet)}")
        lines.append(f"Start state: {self.start_state}")
        lines.append(f"Final states: {sorted(self.final_states)}")
        lines.append("Transitions:")
        for state in sorted(self.transitions):
            for symbol in sorted(self.transitions[state]):
                lines.append(f"  {state} --{symbol}--> {self.transitions[state][symbol]}")
        return "\n".join(lines)
