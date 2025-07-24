

from minimization_algorithm import export_minimization_to_latex, DFA
from cnf_algorithm import convert_to_cnf, export_cnf_to_latex, Grammar
from cyk_algorithm import export_cyk_to_latex, CYKParser
from nfa_determinization import NFA, nfa_to_dfa, dfa_to_latex


def minimize_dfa_from_data(dfa_data: dict, output_file: str = "minimized_dfa.tex"):
    """Takes DFA definition as dict, minimizes it, and exports LaTeX."""
    dfa = DFA(
        states=dfa_data['states'],
        alphabet=dfa_data['alphabet'],
        transitions=dfa_data['transitions'],
        start_state=dfa_data['start'],
        final_states=dfa_data['final']
    )
    export_minimization_to_latex(dfa, filename=output_file.replace(".tex", ""))
    return dfa


def convert_grammar_to_cnf_from_data(grammar_data: dict, output_file: str = "cnf_output.tex"):
    grammar = Grammar(
        variables=grammar_data['variables'],
        terminal_symbols=grammar_data['terminals'],
        start_variable=grammar_data['start'],
        rules={k: [list(p) for p in grammar_data['rules'][k]] for k in grammar_data['rules']}
    )
    cnf_grammar, steps = convert_to_cnf(grammar)
    export_cnf_to_latex(steps, cnf_grammar, output_file=output_file)
    return cnf_grammar



def run_cyk_from_data(grammar_data: dict, test_words: list[str]):
    grammar = Grammar(
        variables=grammar_data['variables'],
        terminal_symbols=grammar_data['terminals'],
        start_variable=grammar_data['start'],
        rules=grammar_data['rules']
    )
    for word in test_words:
        export_cyk_to_latex(word, grammar, f"cyk_{word}.tex")

def determinize_nfa_from_data(nfa_data: dict, output_file: str = "determinization_output.tex"):
    nfa = NFA(
        states=nfa_data['states'],
        alphabet=nfa_data['alphabet'],
        transitions=nfa_data['transitions'],
        start_state=nfa_data['start'],
        final_states=nfa_data['final']
    )
    dfa = nfa_to_dfa(nfa)
    dfa_to_latex(dfa, output_file=output_file)
    return dfa

