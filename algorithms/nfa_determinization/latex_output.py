from nfa_determinization.dfa import DFA
import os
from pathlib import Path

def dfa_to_latex(dfa: DFA, output_file: str = "dfa_output.tex") -> None:
    """
    Generates a LaTeX representation of the DFA and writes it to a file.

    Parameters:
    - dfa: The DFA object to be converted to LaTeX.
    - output_file: The name of the output file (default: "dfa_output.tex").
    """
    latex = []
    print(f"Generating LaTeX for DFA with {len(dfa.states)} states, {len(dfa.alphabet)} symbols, and {len(dfa.transitions)} transitions...")

    # Beginning of latex
    latex.append(r"\documentclass{article}")
    latex.append(r"\usepackage{amsmath}")
    latex.append(r"\usepackage{amssymb}")
    latex.append(r"\begin{document}")

    latex.append(r"Potenzmengenkonstruktion, wobei nur die erreichbaren Zustände betrachtet werden:")

    #Table
    latex.append(r"\[")
    latex.append(r"\begin{array}{l||" + "l|" * len(dfa.alphabet) + r"}")
    latex.append(r"  \text{Zustand/Nachfolge bei} & " + " & ".join(sorted(dfa.alphabet)) + r" \\\hline\hline")
    
    for state in sorted(dfa.transitions, key=lambda s: sorted(s)):
        row = r"  \{" + ", ".join(sorted(state)) + r"\}"
        for symbol in sorted(dfa.alphabet):
            dest = dfa.transitions[state].get(symbol, set())
            dest_str = r"\{" + ", ".join(sorted(dest)) + r"\}" if dest else r"\emptyset"
            row += r" & " + dest_str
        latex.append(row + r" \\")
    
    latex.append(r"\end{array}")
    latex.append(r"\]")

    # Start and Final States
    latex.append(r"Startzustand $\{" + ", ".join(sorted(dfa.start_state)) + r"\}$ und Endzustände:")
    latex.append(r"$\{" + r"\}, \{".join(", ".join(sorted(state)) for state in sorted(dfa.final_states)) + r"\}$.")

    # End of latex
    latex.append(r"\end{document}")

    # Ensure the output folder exists
    project_root = Path(__file__).resolve().parent.parent.parent
    output_folder = project_root / "output"
    output_folder.mkdir(exist_ok=True)

    # Write to file in the output folder
    output_path = output_folder / output_file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(latex))
    print(f"LaTeX file saved to {output_path}")
    output_folder = project_root / "output"
    output_folder.mkdir(exist_ok=True)

    # Write to file in the output folder
    output_path = output_folder / output_file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(latex))
    print(f"LaTeX file saved to {output_path}")
