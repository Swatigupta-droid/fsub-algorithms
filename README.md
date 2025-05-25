# FSuB Algorithms

This project contains Python implementations of algorithms from the course *Formale Sprachen und Berechenbarkeit*, including DFA minimization with LaTeX and DOT output.

## Installation

Inside the "fsub-algorithms" folder, install the required dependencies:

```bash
pip install .
```

Or alternatively:

```bash
python -m pip install .
```
## Usage

### One approach

In the command line type:

```bash
python main.py [path-to-the-yaml-file] .
```

Example:

```bash
python main.py output\minimization\dfa.yaml .
```

The latex output file will appear in the output folder.
You will see the minimized automaton in dot language as output in your terminal.

### Second approach

1. Create a python file anywhere in the project, copy the code in "test.py" 
in the folder test/minimization. Adjust it to your needs. 
2. Run the new file. 

The latex output file will appear in the output folder.
You will see the minimized automaton in dot language as output in your terminal.