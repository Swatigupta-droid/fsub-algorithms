from minimization_algorithm import *
from cnf_algorithm import *
import sys

def main():
    if len(sys.argv) < 3 or sys.argv[1] in ('-h', '--help'):
        print_help()
        sys.exit(0 if sys.argv[1] in ('-h', '--help') else 1)

    mode = sys.argv[1]
    input_file = sys.argv[2]

    try:
        if mode == "dfa":           
            dfa_components = DFAParser.parse_file(input_file)
            dfa = DFA(                
                states=dfa_components['states'],
                alphabet=dfa_components['alphabet'],                
                transitions=dfa_components['transitions'],
                start_state=dfa_components['start'],                
                final_states=dfa_components['final']
            )            
            
            export_minimization_to_latex(dfa)

        elif mode == "cnf":
            grammar_data = GrammarParser.parse_file(input_file)
            grammar_obj = Grammar(
                variables=grammar_data['variables'],
                terminal_symbols=grammar_data['terminals'],
                start_variable=grammar_data['start'],
                rules={k: [list(p) for p in grammar_data['rules'][k]] for k in grammar_data['rules']}
            )
            cnf_grammar, steps = convert_to_cnf(grammar_obj)
            export_cnf_to_latex(steps, cnf_grammar)
            print("✅ CNF LaTeX output saved to cnf_output.tex")
            
            #latex_code = generate_latex_steps(steps)            
            #with open("output.tex", "w") as f:
            #    f.write(latex_code)            
            #    print("✅ CNF output saved to output.tex")
            
        else:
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
    print("  python main.py cnf <path_to_grammar_yaml>")
    print("Modes:")
    print("  dfa     minimize DFA and export LaTeX")
    print("  cnf     convert Grammar to CNF and export LaTeX")

if __name__ == "__main__":
    main()