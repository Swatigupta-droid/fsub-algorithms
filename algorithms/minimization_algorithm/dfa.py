from typing import Set, Dict
import yaml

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
    
    def to_dict(self) -> Dict[str, any]:

        return {
            "states":     sorted(self.states),
            "alphabet":   sorted(self.alphabet),
            "transitions": {
                state: {sym: tgt for sym, tgt in trans.items()}
                for state, trans in self.transitions.items()
            },
            "start":      self.start_state,
            "final":      sorted(self.final_states),
        }

    def to_yaml(self) -> str:
        
        return yaml.safe_dump(self.to_dict(), sort_keys=False)

    @classmethod
    def from_yaml(cls, yaml_text: str) -> "DFA":

        data = yaml.safe_load(yaml_text)
        return cls(
            states=set(data["states"]),
            alphabet=set(data["alphabet"]),
            transitions={s: dict(data["transitions"][s]) for s in data["transitions"]},
            start_state=data["start"],
            final_states=set(data["final"]),
        )
