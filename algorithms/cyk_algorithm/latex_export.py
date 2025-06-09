from typing import List, Set, Dict, Tuple
import os
from .grammar import Grammar 
from .cyk import cyk_parse

def generate_latex_by_diagonal(P: List[List[Set[str]]], word: str) -> str:

    n = len(word)
    lines: List[str] = []


    col_spec = "|" + "c|" * n
    lines.append(r"\begin{tabular}{" + col_spec + "}")
    lines.append(r"\hline")


    header = " & ".join([f"${ch}$" for ch in word]) + r" \\"
    lines.append(header)
    lines.append(r"\hline\hline")


    for r in range(n):
        row_cells: List[str] = []
        max_c = n - r  
        for c in range(max_c):
            i = c
            j = c + r
            if P[i][j]:

                joined = ",".join(sorted(P[i][j]))
                row_cells.append(f"${joined}$")
            else:
                row_cells.append("~")


        line = " & ".join(row_cells) + r"\\"
        lines.append(line)


        lines.append(r"\cline{1-" + str(n - r) + "}")

    lines.append(r"\end{tabular}\\\\")
    return "\n".join(lines)


def export_cyk_to_latex(word: str, grammar: Grammar, output_file: str):

    result, P, derivation = cyk_parse(grammar, word)

    latex: List[str] = []

    latex.append(rf"Tabelle für CYK auf ${word}$\\")
    latex.append("")  


    latex.append(generate_latex_by_diagonal(P, word))
    latex.append("") 


    if result:
        latex.append(
            rf"Damit liegt ${word}$ in $L(H)$ (unterstes Kästchen enthält das Symbol $S$).\\"
        )
        derivation = r"\\Ableitung: " + "$" + " ".join(derivation) + "$"
        latex.append(derivation)
    else:
        latex.append(
            rf"Damit liegt ${word}$ nicht in $L(H)$ (unterstes Kästchen enthält nicht das Symbol $S$).\\"
        )


    folder = "output"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, output_file)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(latex))

    print(f"-> LaTeX für '{word}' geschrieben in '{path}'.")

