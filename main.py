from minimization_algorithm import *
import sys

def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        DFAParser.show_help()
        sys.exit(0 if len(sys.argv) == 2 else 1)
    
    try:
        print(f"Loading DFA from: {sys.argv[1]}")
        dfa_components = DFAParser.parse_file(sys.argv[1])
        
        dfa = DFA(
            states=dfa_components['states'],
            alphabet=dfa_components['alphabet'],
            transitions=dfa_components['transitions'],
            start_state=dfa_components['start'],
            final_states=dfa_components['final']
        )

        export_minimization_to_latex(dfa)

    except Exception as e:
        print(f"❌ ERROR: {e}")
        DFAParser.show_help()
        sys.exit(1)

if __name__ == "__main__":
    main()