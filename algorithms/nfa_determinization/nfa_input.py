import yaml
from pathlib import Path
import sys
from typing import Dict, Set, List, Tuple, Any


class NFAParser:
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

    @staticmethod
    def parse_input(yaml_text: str) -> "NFAParser":
        try:
            data = yaml.safe_load(yaml_text)
            if not data:
                raise ValueError("Empty YAML content")

            def validate(key: str, expected_type: Any):
                if key not in data:
                    raise ValueError(f"Missing required field: '{key}'")
                if not isinstance(data[key], expected_type):
                    raise ValueError(f"'{key}' must be {expected_type.__name__}")
                return data[key]

            start = str(validate("start", (str, int)))
            final = [str(f) for f in validate("final", list)]
            transitions_raw = validate("transitions", dict)

            states: Set[str] = set()
            alphabet: Set[str] = set()
            transitions: Dict[str, Dict[str, List[str]]] = {}

            for src, mapping in transitions_raw.items():
                src = str(src)
                states.add(src)
                if not isinstance(mapping, dict):
                    raise ValueError(f"Transitions for state '{src}' must be a dict")

                transitions[src] = {}
                for symbol, targets in mapping.items():
                    symbol = str(symbol)
                    alphabet.add(symbol)

                    if not isinstance(targets, list):
                        raise ValueError(f"Transition target for {src} --{symbol}--> must be a list")
                    clean_targets = [str(t) for t in targets]
                    for t in clean_targets:
                        states.add(t)

                    transitions[src][symbol] = clean_targets

            states.update(final)
            states.add(start)

            return NFAParser(
                states=states,
                alphabet=alphabet,
                transitions=transitions,
                start_state=start,
                final_states=set(final)
            )

        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML: {str(e)}")
        except Exception as e:
            raise ValueError(str(e))

    @staticmethod
    def parse_input_file(filepath: str) -> "NFAParser":
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return NFAParser.parse_input(content)
        except Exception as e:
            raise ValueError(f"Failed to parse NFA file: {str(e)}")

    def __str__(self):
        lines = [
            f"Start State: {self.start_state}",
            f"Final States: {sorted(self.final_states)}",
            f"States: {sorted(self.states)}",
            f"Alphabet: {sorted(self.alphabet)}",
            "Transitions:"
        ]
        for src in sorted(self.transitions.keys()):
            for symbol in sorted(self.transitions[src].keys()):
                targets = ", ".join(self.transitions[src][symbol])
                lines.append(f"  {src} --{symbol}--> {targets}")
        return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python nfa_input.py <your_nfa_file.yaml>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"File not found: {sys.argv[1]}")
        sys.exit(1)

    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        nfa = NFAParser.parse_input(content)
        print("NFA successfully loaded.\n")
        print(nfa)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
