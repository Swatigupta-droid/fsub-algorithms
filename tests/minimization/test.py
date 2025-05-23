from minimization_algorithm import *

dfa = DFA(
    states={'q1', 'q2', 'q3', 'q4', 'q5' , 'q6', 'q7'},
    alphabet={'a', 'b'},
    transitions={
        'q1': {'a': 'q3', 'b': 'q2'},
        'q2': {'a': 'q1', 'b': 'q4'},
        'q3': {'a': 'q1', 'b': 'q5'},
        'q4': {'a': 'q6', 'b': 'q5'},
        'q5': {'a': 'q6', 'b': 'q4'},
        'q6': {'a': 'q6', 'b': 'q6'},
        'q7': {'a': 'q6', 'b': 'q6'}
    },
    start_state='q1',
    final_states={'q6'}
)

export_minimization_to_latex(dfa)