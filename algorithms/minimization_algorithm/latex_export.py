from pylatex import Document, NoEscape
import os
from .algorithm import *

def generate_latex_table_from_traces(states, traces):
    
    state_indices = {s: i for i, s in enumerate(states)}
    n = len(states)
    table = [["" for _ in range(n)] for _ in range(n)]
    explanations = {}

    for s1, s2, step, explanation in traces:
        i = state_indices[s1]
        j = state_indices[s2]
        if i < j:
            i, j = j, i
        table[i][j] = f"\\eqref{{{step}}}"
        explanations[step] = explanation

    
    col_spec = "c|" + "|".join(["c"] * (n - 1)) + "|"
    latex = [rf"\begin{{tabular}}{{{col_spec}}}"]

    
    for i in range(1, n):
        row = [f"${states[i]}$"]
        for j in range(1, i + 1):
            row.append(table[i][j - 1] or "")
        if i < n - 1:
            remaining = n - 1 - i
            row.append(rf"\multicolumn{{{remaining}}}{{c}}{{}}")
            total_columns = i + 1 + 1 
        else:
            total_columns = n
        latex.append("  " + " & ".join(row) + r" \\ " + rf"\cline{{1-{total_columns}}}")

    footer = [""] + [f"${states[i]}$" for i in range(n - 1)]
    latex.append("  " + " & ".join(footer) + r" \\")
    latex.append(r"\end{tabular}")

    return "\n".join(latex), explanations

def export_minimization_to_latex(dfa, filename="minimization"):

    result = minimize(dfa)
    traces = result["traces"]
    states = result["states"]
    removed = result.get("removed", [])
    minimized_dfa = result["minimized_dfa"]

    print("\nMinimized automaton in the dot language:\n")
    print(dfa_to_dot(minimized_dfa))

    table_latex, explanations = generate_latex_table_from_traces(states, traces)

    doc = Document(documentclass=None, lmodern=False)

    if removed:
        removed_tex = ", ".join(rf"{s}" for s in removed)
        doc.append(NoEscape(
            rf"\noindent Wir müssen erst einmal jene Zustände entfernen, die aus dem Startzustand nicht erreichbar sind. "
            rf"In diesem Fall ist das $\{{{removed_tex}\}}$.  \\[1em]"
        ))

    # Table
    doc.append(NoEscape(r"Jetzt müssen wir die erkennungsäquivalenten Zustände finden. \\ Minimierungstabelle: \\\\"))
    doc.append(NoEscape(table_latex))

    # Traces
    doc.append(NoEscape(r"\begin{align}"))
    for i, step in enumerate(sorted(explanations.keys()), start=1):
        explanation = explanations[step].replace("_", r"\_")
        ending = r"\\" if i < len(explanations) else ""  
        doc.append(NoEscape(rf"\tag{{{i}}} \label{{{step}}} & \text{{{explanation}}} {ending}"))
    doc.append(NoEscape(r"\end{align}"))

    # Merge
    if result["merged"]:
        doc.append(NoEscape(r"Die folgenden Zustände sind daher äquivalent und werden im Äquivalenzklassenautomat verschmolzen:\\[0.5em]"))
        for line in result["merged"]:
            doc.append(NoEscape(line + r"\\"))

    doc.append(NoEscape(rf"\\Der Minimalautomat ist daher $𝒜''$:"))

    folder_path = "output"
    if not os.path.isdir(folder_path):
        os.makedirs(folder_path)

    doc.generate_tex(f"{folder_path}/{filename}")
    return filename
