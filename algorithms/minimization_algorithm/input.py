import yaml
from pathlib import Path
import sys

class DFAParser:
    @staticmethod
    def show_help():
        print("""
DFA YAML FORMAT REQUIREMENTS:
----------------------------
states: [1, 2, 3]          # List of states (numbers or strings)
alphabet: [a, b]           # List of symbols
start: 1                   # Initial state
final: [3]                 # Accepting states
transitions:               # State transitions
  1:                       # State 1
    a: 2                   # On 'a' goes to 2
    b: 1                   # On 'b' stays at 1
  2:
    a: 3
    b: 1
  3:
    a: 3
    b: 3

EXAMPLE USAGE:
              
python main.py input minimization dfa.yaml
""")

    @staticmethod
    def parse(yaml_text):
        """Robust YAML parser with detailed error reporting"""
        try:
            # Normalize line endings and fix common syntax errors
            normalized = '\n'.join(line.rstrip() for line in yaml_text.splitlines())
            data = yaml.safe_load(normalized)
            
            if not data:
                raise ValueError("Empty YAML content")

            # Convert all values to strings and validate
            def validate(key, required_type, optional=False):
                if key not in data:
                    if optional: return None
                    raise ValueError(f"Missing required field: '{key}'")
                if not isinstance(data[key], required_type):
                    raise ValueError(f"'{key}' must be a {required_type.__name__}")
                return data[key]

            states = [str(s) for s in validate('states', list)]
            alphabet = [str(a) for a in validate('alphabet', list)]
            start = str(validate('start', (str, int)))
            final = [str(f) for f in validate('final', list)]
            transitions = validate('transitions', dict)

            # Validate transitions
            valid_transitions = {}
            for state, trans in transitions.items():
                state = str(state)
                if state not in states:
                    raise ValueError(f"Transition state '{state}' not in states list")
                
                if not isinstance(trans, dict):
                    raise ValueError(f"Transitions for state '{state}' must be key-value pairs")
                
                valid_transitions[state] = {}
                for symbol, target in trans.items():
                    symbol = str(symbol)
                    target = str(target)
                    if symbol not in alphabet:
                        raise ValueError(f"Symbol '{symbol}' not in alphabet")
                    if target not in states:
                        raise ValueError(f"Target state '{target}' not in states list")
                    valid_transitions[state][symbol] = target

            return {
                'states': set(states),
                'alphabet': set(alphabet),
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
        """Handle file reading with proper encoding"""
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
