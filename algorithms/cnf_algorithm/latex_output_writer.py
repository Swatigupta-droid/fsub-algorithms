import os
from pathlib import Path
from .grammar import Grammar

def export_cnf_to_latex(steps: list, grammar: Grammar, output_file: str = "cnf_output.tex"):
    latex = []


    latex.append(r"\begin{document}")
    latex.append(r"Wir befolgen die 4 Schritte, die in der Vorlesung gezeigt worden sind:")
    
    latex.append(r"\begin{enumerate}[1.]")

    previous_variables = set(grammar.rules.keys())
    previous_grammar = grammar

    for _, (desc, step_grammar, new_productions) in enumerate(steps):
        latex.append(rf"\item {desc}")
        if previous_grammar.rules != step_grammar.rules:
            latex.append(format_grammar(step_grammar, new_productions, previous_variables))
            previous_variables = set(step_grammar.rules.keys())
        else:
            latex.append(r"N/A")
        previous_grammar = step_grammar

    latex.append(r"\end{enumerate}")

    latex.append(format_final_grammar(grammar))

    latex.append(r"\end{document}")

    folder_path = "output"
    if not os.path.isdir(folder_path):
        os.makedirs(folder_path)
    output_path = folder_path + "/" + output_file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(latex))

def format_grammar(grammar, new_productions, previous_variables=None):
    latex = []
    latex.append(r"    \begin{align*}")
    

    if previous_variables is None:
        previous_variables = set()
    
    new_variables = {lhs for lhs in grammar.rules if lhs not in previous_variables}

    sorted_vars = sorted(grammar.rules.keys())
    sorted_vars = [grammar.start_variable] + [var for var in sorted_vars if var != grammar.start_variable]

    for var in sorted_vars:
        formatted = []
        for prod in grammar.rules[var]:
            prod_tuple = tuple(prod)
            content = "".join(prod) if prod else r"\varepsilon"
            if (var, prod_tuple) in new_productions:
                content = r"\textcolor{red}{" + content + "}"
            formatted.append(content)
        joined_prods = r" \mid ".join(formatted)
        lhs = rf"\textcolor{{red}}{{{var}}}" if var in new_variables else var
        latex.append(rf"    {lhs} &\rightarrow {joined_prods} \\")
    latex.append(r"    \end{align*}")
    return "\n".join(latex)

def format_final_grammar(grammar: Grammar) -> str:
    vars_str = ", ".join(sorted(grammar.variables))
    terms_str = ", ".join(sorted(grammar.terminal_symbols))
    start = grammar.start_variable
    return rf"CNF Grammatik \[\mathcal{{G}}' = (\{{{vars_str}\}}, \{{{terms_str}\}}, P', {start})\] mit $P'$ wie oben."


