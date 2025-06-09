from typing import List, Set, Dict, Tuple
import os
from grammar import Grammar 


def cyk_parse(grammar: Grammar, word: str) -> Tuple[bool, List[List[Set[str]]]]:

    n = len(word)
    if n == 0:
        return False, []

    
    term_to_vars: Dict[str, Set[str]] = {}      
    bin_to_vars: Dict[Tuple[str, str], Set[str]] = {}  

    for head, prods in grammar.rules.items():
        for prod in prods:
            if len(prod) == 1 and prod[0] in grammar.terminal_symbols:
                a = prod[0]
                term_to_vars.setdefault(a, set()).add(head)
            elif len(prod) == 2:
                B, C = prod[0], prod[1]
                bin_to_vars.setdefault((B, C), set()).add(head)

   
    P: List[List[Set[str]]] = [[set() for _ in range(n)] for _ in range(n)]

    
    for i, ch in enumerate(word):
        if ch not in grammar.terminal_symbols:
            
            return False, []
        for A in term_to_vars.get(ch, set()):
            P[i][i].add(A)

   
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            
            for k in range(i, j):
                for B in P[i][k]:
                    for C in P[k+1][j]:
                        for A in bin_to_vars.get((B, C), set()):
                            P[i][j].add(A)


    return (grammar.start_variable in P[0][n-1]), P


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

    lines.append(r"\end{tabular}")
    return "\n".join(lines)


def export_cyk_document(word: str, grammar: Grammar, output_file: str):

    result, P = cyk_parse(grammar, word)

    latex: List[str] = []

    latex.append(f"Tabelle für CYK auf ${word}$")
    latex.append("")  


    latex.append(generate_latex_by_diagonal(P, word))
    latex.append("") 


    if result:
        latex.append(
            f"Damit liegt ${word}$ in $L(H)$ (unterstes Kästchen enthält das Symbol $S$)."
        )
        # Future Ableitung
    else:
        latex.append(
            f"Damit liegt ${word}$ nicht in $L(H)$ (unterstes Kästchen enthält nicht das Symbol $S$)."
        )


    folder = "output"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, output_file)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(latex))

    print(f"-> LaTeX für '{word}' geschrieben in '{path}'.")



if __name__ == "__main__":

    variables = {"S", "W", "A", "B", "U", "V"}
    terminals = {"a", "b"}
    rules = {
        "S": [["W", "W"]],
        "W": [["A", "U"], ["B", "V"], ["a"], ["b"]],
        "U": [["W", "A"]],
        "V": [["W", "B"]],
        "A": [["a"]],
        "B": [["b"]],
    }
    start = "S"

    G = Grammar(variables, terminals, rules, start)

    export_cyk_document("aabbaba", G, "cyk_aabbaba.tex")
    export_cyk_document("abbbabab", G, "cyk_abbbabab.tex")
