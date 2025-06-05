import yaml
from pathlib import Path
import sys

class DFAParser:
    @staticmethod
    def show_help():
        print("""
DFA YAML FORMAT REQUIREMENTS:
----------------------------
start: 1                   # Initial state
final: [3]                 # Accepting states
transitions:               # State transitions
  1:                       # State 1
    a: 2                   # On 'a' goes to 2; a is the alphabet
    b: 1                   # On 'b' stays at 1
  2:
    a: 3
    b: 1
  3:
    a: 3
    b: 3

EXAMPLE USAGE:
              
python main.py input\minimization\dfa.yaml
""")

    @staticmethod
    def parse(yaml_text):
        """YAML parser that infers states and alphabet from transitions"""
        try:
            normalized = '\n'.join(line.rstrip() for line in yaml_text.splitlines())
            data = yaml.safe_load(normalized)

            if not data:
                raise ValueError("Empty YAML content")

            def validate(key, required_type):
                if key not in data:
                    raise ValueError(f"Missing required field: '{key}'")
                if not isinstance(data[key], required_type):
                    raise ValueError(f"'{key}' must be a {required_type.__name__}")
                return data[key]

            start = str(validate('start', (str, int)))
            final = [str(f) for f in validate('final', list)]
            transitions = validate('transitions', dict)

            states = set()
            alphabet = set()
            valid_transitions = {}

            for state, trans in transitions.items():
                state = str(state)
                states.add(state)

                if not isinstance(trans, dict):
                    raise ValueError(f"Transitions for state '{state}' must be key-value pairs")

                valid_transitions[state] = {}
                for symbol, target in trans.items():
                    symbol = str(symbol)
                    target = str(target)
                    alphabet.add(symbol)
                    states.add(target)
                    valid_transitions[state][symbol] = target

            return {
                'states': states,
                'alphabet': alphabet,
                'start': start,
                'final': set(final),
                'transitions': valid_transitions
            }

        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML syntax:\n{str(e)}")
        except Exception as e:
            raise ValueError(str(e))

    @staticmethod
    def parse_file(filepath):
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    raise ValueError("File is empty")
                return DFAParser.parse(content)
        except UnicodeDecodeError:
            try:
                with open(path, 'r', encoding='latin-1') as f:
                    return DFAParser.parse(f.read())
            except Exception as e:
                raise ValueError(f"Failed to read file: {str(e)}")
