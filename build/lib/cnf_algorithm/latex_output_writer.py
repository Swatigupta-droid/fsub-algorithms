import os
from pathlib import Path
from .grammar import Grammar

def export_cnf_to_latex(steps: list, grammar: Grammar, output_file: str = "cnf_output.tex"):
    latex = []

    latex.append(r"\documentclass{article}")
    latex.append(r"\usepackage[utf8]{inputenc}")
    latex.append(r"\usepackage{amsmath}")
    latex.append(r"\usepackage{amssymb}")
    latex.append(r"\usepackage{geometry}")
    latex.append(r"\geometry{a4paper, margin=1in}")
    latex.append(r"\title{CNF Transformation Report}")
    latex.append(r"\begin{document}")
    latex.append(r"\maketitle")

    latex.append(r"\section*{Initial Grammar}")
    latex.append(format_grammar(grammar))

    for index, (desc, step_grammar) in enumerate(steps):
        latex.append(rf"\section*{{Step {index + 1}: {desc}}}")
        latex.append(format_grammar(step_grammar))

    latex.append(r"\end{document}")

    output_path = Path(output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(latex))
    print(f"✅ CNF LaTeX output written to {output_path}")

def format_grammar(grammar: Grammar) -> str:
    latex = []
    latex.append(r"\begin{itemize}")
    latex.append(f"  \item \textbf{{Variables}}: $\{{{', '.join(sorted(grammar.variables))}\}}$")
    latex.append(f"  \item \textbf{{Terminals}}: $\{{{', '.join(sorted(grammar.terminal_symbols))}\}}$")
    latex.append(f"  \item \textbf{{Start Variable}}: {grammar.start_variable}")
    latex.append(r"  \item \textbf{Productions}:")
    latex.append(r"    \begin{align*}")
    for var in sorted(grammar.rules):
        productions = ["".join(prod) if prod else "\varepsilon" for prod in grammar.rules[var]]
        latex.append(f"    {var} &\rightarrow {' \mid '.join(productions)} \\")
    latex.append(r"    \end{align*}")
    latex.append(r"\end{itemize}")
    return "\n".join(latex)
