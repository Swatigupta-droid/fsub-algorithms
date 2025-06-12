import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent)) 
from typing import Dict, Set, FrozenSet, List
from collections import deque
from nfa_determinization.latex_output import dfa_to_latex
from nfa_determinization.nfa import NFA
from nfa_determinization.dfa import DFA
from nfa_determinization.nfa_input import NFAParser


def nfa_to_dfa(nfa: NFA) -> DFA: 
    # Step 1: Initialize the DFA components
    dfa_states: Set[FrozenSet[str]] = set()
    dfa_transitions: Dict[FrozenSet[str], Dict[str, FrozenSet[str]]] = {}
    start_state: FrozenSet[str] = frozenset([nfa.start_state])
    dfa_states.add(start_state)
    queue = deque([start_state])
    final_states: Set[FrozenSet[str]] = set()

    # Step 2: Perform the subset construction algorithm
    while queue:
        current_dfa_state = queue.popleft()
        current_nfa_states = set()
        for s in current_dfa_state:
            if s in nfa.final_states:
                final_states.add(current_dfa_state)
                break

        # For each symbol in the NFA's alphabet
        for symbol in nfa.alphabet:
            # Step 2a: Find all NFA states that can be reached from any state in the current DFA state
            for nfa_state in current_dfa_state:
                if nfa_state in nfa.transitions and symbol in nfa.transitions[nfa_state]:
                    for dest in nfa.transitions[nfa_state][symbol]:
                        current_nfa_states.add(dest)

            # Step 2b: Create a new DFA state for the set of NFA states, if it doesn't exist
            if current_nfa_states:
                new_dfa_state = frozenset(current_nfa_states)
                if new_dfa_state not in dfa_states:
                    dfa_states.add(new_dfa_state)
                    queue.append(new_dfa_state)

                # Step 2c: Add the transition to the DFA transition table
                if current_dfa_state not in dfa_transitions:
                    dfa_transitions[current_dfa_state] = {}
                dfa_transitions[current_dfa_state][symbol] = new_dfa_state

            current_nfa_states = set()  # Clear for the next symbol

    # Step 3: Construct and return the DFA
    dfa = DFA(
        states=dfa_states,
        alphabet=nfa.alphabet,
        transitions=dfa_transitions,
        start_state=start_state,
        final_states=final_states
    )

    return dfa


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python nfa_to_dfa.py <nfa_file.yaml>")
        sys.exit(1)

    try:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse YAML and create NFA
        nfa_dict = NFAParser.parse_input(content)
        nfa = NFA(**nfa_dict)
        
        # Convert to DFA
        dfa = nfa_to_dfa(nfa)
        print("NFA successfully converted to DFA.")
        print(dfa)
        
        # Generate LaTeX output
        dfa_to_latex(dfa, output_file="dfa_output.tex")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)