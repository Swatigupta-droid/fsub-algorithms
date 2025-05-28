import yaml
from pathlib import Path

def validate_dfa_yaml(file_path):
    try:
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        # Required fields check
        required = ['states', 'alphabet', 'start', 'final', 'transitions']
        if not all(field in data for field in required):
            missing = [field for field in required if field not in data]
            raise ValueError(f"Missing required fields: {missing}")

        # Type checks
        if not isinstance(data['states'], list):
            raise ValueError("'states' must be a list")
        if not isinstance(data['alphabet'], list):
            raise ValueError("'alphabet' must be a list")
        if not isinstance(data['final'], list):
            raise ValueError("'final' must be a list")
        if not isinstance(data['transitions'], dict):
            raise ValueError("'transitions' must be a dictionary")

        # Transition validation
        for state, trans in data['transitions'].items():
            if state not in data['states']:
                raise ValueError(f"State '{state}' in transitions not found in states list")
            for symbol, target in trans.items():
                if symbol not in data['alphabet']:
                    raise ValueError(f"Symbol '{symbol}' not in alphabet")
                if target not in data['states']:
                    raise ValueError(f"Target state '{target}' not found in states")

        print("✅ YAML is valid!")
        return True

    except yaml.YAMLError as e:
        print(f"❌ Invalid YAML syntax: {e}")
    except Exception as e:
        print(f"❌ Validation error: {e}")
    return False

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python yaml_validator.py <file.yaml>")
        sys.exit(1)
    
    validate_dfa_yaml(sys.argv[1])