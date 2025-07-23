from minimization_algorithm import *
from cnf_algorithm import *
from cyk_algorithm import *
from nfa_determinization import NFAParser, NFA, nfa_to_dfa, dfa_to_latex
import sys

def main():
    if len(sys.argv) < 3 or sys.argv[1] in ('-h', '--help'):
        print_help()
        sys.exit(0 if sys.argv[1] in ('-h', '--help') else 1)

    mode = sys.argv[1]
    input_file = sys.argv[2]
 
    try:
        match mode:
            case "dfa":
                dfa_components = DFAParser.parse_file(input_file)
                dfa = DFA(
                    states=dfa_components['states'],
                    alphabet=dfa_components['alphabet'],
                    transitions=dfa_components['transitions'],
                    start_state=dfa_components['start'],
                    final_states=dfa_components['final']
                )
                export_minimization_to_latex(dfa)

            case "cnf":
                grammar_data = GrammarParser.parse_file(input_file)
                grammar_obj = Grammar(
                    variables=grammar_data['variables'],
                    terminal_symbols=grammar_data['terminals'],
                    start_variable=grammar_data['start'],
                    rules={k: [list(p) for p in grammar_data['rules'][k]] for k in grammar_data['rules']}
                )
                cnf_grammar, steps = convert_to_cnf(grammar_obj)
                export_cnf_to_latex(steps, cnf_grammar)

            case "cyk":
                parser, test_words = CYKParser.parse_file(input_file)
                grammar_obj = Grammar(
                    variables=parser.variables,
                    terminal_symbols=parser.terminals,
                    start_variable=parser.start_variable,
                    rules=parser.rules
                )
                for word in test_words:
                    export_cyk_to_latex(word, grammar_obj, f"cyk_{word}.tex")

            case "determinization":
                nfa_parser = NFAParser.parse_input_file(input_file)
                nfa = NFA(
                    states=nfa_parser.states,
                    alphabet=nfa_parser.alphabet,
                    transitions=nfa_parser.transitions,
                    start_state=nfa_parser.start_state,
                    final_states=nfa_parser.final_states
                )
                dfa = nfa_to_dfa(nfa)
                dfa_to_latex(dfa, output_file="determinization_output.tex")

            case _:
                print(f"❌ Unknown mode: {mode}")
                print_help()
                sys.exit(1)


    except Exception as e:
        print(f"❌ ERROR: {e}")
        print_help()
        sys.exit(1)


def print_help():
    print("Usage:")
    print("  python main.py dfa <path_to_dfa_yaml>")
    print("  python main.py determinization <path_to_nfa_yaml>")
    print("  python main.py cnf <path_to_grammar_yaml>")
    print("Modes:")
    print("  dfa             minimize DFA and export LaTeX")
    print("  determinization convert NFA to DFA and export LaTeX")
    print("  cnf             convert Grammar to CNF and export LaTeX")

if __name__ == "__main__":
    main()