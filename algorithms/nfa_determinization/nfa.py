from typing import Dict, Set, List


class NFA:
    def __init__(
        self,
        states: Set[str],
        alphabet: Set[str],
        transitions: Dict[str, Dict[str, List[str]]],
        start_state: str,
        final_states: Set[str]
    ):
        self.states = states
        self.alphabet = alphabet
        self.transitions = transitions
        self.start_state = start_state
        self.final_states = final_states

    def __str__(self) -> str:
        lines = []
        lines.append(f"States: {sorted(self.states)}")
        lines.append(f"Alphabet: {sorted(self.alphabet)}")
        lines.append(f"Start State: {self.start_state}")
        lines.append(f"Final States: {sorted(self.final_states)}")
        lines.append("Transitions:")
        for state in sorted(self.transitions):
            for symbol in sorted(self.transitions[state]):
                dests = ", ".join(sorted(self.transitions[state][symbol]))
                lines.append(f"  {state} --{symbol}--> {dests}")
        return "\n".join(lines)
