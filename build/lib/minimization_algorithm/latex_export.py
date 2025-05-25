from pylatex import Document, NoEscape
import os
from .algorithm import *

def generate_latex_table_from_traces(states, traces):

    state_indices = {s: i for i, s in enumerate(states)}
    table = [["" for _ in range(len(states))] for _ in range(len(states))]
    explanations = {}

    for s1, s2, step, explanation in traces:
        i = state_indices[s1]
        j = state_indices[s2]
        if i < j:
            i, j = j, i
        table[i][j] = f"\\eqref{{{step}}}"
        explanations[step] = explanation

    latex = [r"\begin{tabular}{c|" + "|".join(["c"] * (len(states) - 1)) + r"c}"]
    for i in range(1, len(states)):
        row = [f"${states[i]}$"]
        for j in range(i):
            row.append(table[i][j] or "")
        latex.append(" & ".join(row) + r" \\ \hline")
    latex.append(" & " + " & ".join(f"${s}$" for s in states[:-1]) + r" \\")
    latex.append(r"\end{tabular}")

    return "\n".join(latex), explanations

def export_minimization_to_latex(dfa, filename="minimization"):

    result = minimize(dfa)
    traces = result["traces"]
    states = result["states"]
    removed = result.get("removed", [])
    minimized_dfa = result["minimized_dfa"]

    # minimized dfa in dot format
    print("\nMinimized automaton in the dot language:\n")
    print(dfa_to_dot(minimized_dfa))

    table_latex, explanations = generate_latex_table_from_traces(states, traces)

    doc = Document()
    doc.preamble.append(NoEscape(r"\usepackage[utf8]{inputenc}"))
    doc.preamble.append(NoEscape(r"\usepackage{amsmath}"))

    # Eliminated states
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
