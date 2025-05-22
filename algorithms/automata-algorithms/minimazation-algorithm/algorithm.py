from dfa import DFA

def find_unreachable_states(dfa):
    reachable = set()
    to_visit = [dfa.start_state]

    while to_visit:
        current = to_visit.pop()
        if current not in reachable:
            reachable.add(current)
            for a in dfa.alphabet:
                next_state = dfa.transitions.get(current, {}).get(a)
                if next_state and next_state not in reachable:
                    to_visit.append(next_state)

    removed = sorted(set(dfa.states) - reachable)

    reachable_states = sorted(reachable)
    reachable_finals = dfa.final_states & reachable
    reachable_transitions = {
        state: {
            a: t for a, t in dfa.transitions[state].items() if t in reachable
        }
        for state in reachable
        if state in dfa.transitions
    }

    return {
        "states": reachable_states,
        "finals": reachable_finals,
        "transitions": reachable_transitions,
        "removed": removed
    }

def minimize(dfa):
    trace = []

    # finding unreachable states
    info = find_unreachable_states(dfa)
    states = info["states"]
    finals = info["finals"]
    transitions = info["transitions"]
    removed = info["removed"]

    if removed:
        trace.append(f"0 Step: Unreachable states: {removed}\n")


    # final, non-final pairs
    pairs = []
    marks = set()
    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            a, b = states[i], states[j]
            pairs.append((a, b))
            if (a in finals) != (b in finals):
                marks.add((a, b))

    if marks:
        line = ", ".join([f"({a}, {b})" for a, b in marks])
        trace.append(f"1 Step: Mark as distinguishable (final vs non-final): {line}")


    # next steps
    changed = True
    step = 1
    while changed:
        changed = False
        for a, b in pairs:
            if (a, b) in marks:
                continue
            for sym in dfa.alphabet:
                to_a = transitions.get(a, {}).get(sym)
                to_b = transitions.get(b, {}).get(sym)
                if to_a == to_b or to_a is None or to_b is None:
                    continue
                if tuple(sorted((to_a, to_b))) in marks:
                    marks.add((a, b))
                    step += 1
                    trace.append(f"{step} Step: Mark ({a}, {b}) as distinguishable because of '{sym}' → ({to_a}, {to_b})")
                    changed = True
                    break

    # finding equivalent states
    parent = {}
    for s in states:
        parent[s] = s

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for p, q in pairs:
        if (p, q) not in marks:
            rp = find(p)
            rq = find(q)
            if rp != rq:
                parent[rq] = rp
                trace.append(f"\nMerge {p} and {q}")

    # grouping equivalent states
    groups = {}
    for s in states:
        rep = find(s)
        if rep not in groups:
            groups[rep] = set()
        groups[rep].add(s)

    # building minimized automaton
    group_names = {}
    for group in groups.values():
        name = "_".join(sorted(group))
        for s in group:
            group_names[s] = name

    new_states = set(group_names.values())
    new_start = group_names[dfa.start_state]
    new_finals = {group_names[s] for s in finals}
    new_transitions = {s: {} for s in new_states}

    for s in states:
        src = group_names[s]
        for a in dfa.alphabet:
            t = transitions.get(s, {}).get(a)
            if t:
                dst = group_names[t]
                new_transitions[src][a] = dst

    minimized_dfa = DFA(
        states=new_states,
        alphabet=dfa.alphabet,
        transitions=new_transitions,
        start_state=new_start,
        final_states=new_finals
    )

    return {
        "trace": trace,
        "dfa": minimized_dfa
    }
def export_minimization_to_latex(trace, minimized_dfa):
    latex = []

    latex.append(r"\documentclass{article}")
    latex.append(r"\usepackage[utf8]{inputenc}")
    latex.append(r"\usepackage{amsmath}")
    latex.append(r"\usepackage{geometry}")
    latex.append(r"\usepackage{tikz}")
    latex.append(r"\geometry{a4paper, margin=1in}")
    latex.append(r"\title{DFA Minimization Report}")
    latex.append(r"\begin{document}")
    latex.append(r"\maketitle")

    latex.append(r"\section*{Minimization Steps}")
    latex.append(r"\begin{enumerate}")
    for step in trace:
        step = step.replace("_", r"\_")  # escape underscores
        latex.append(r"\item " + step)
    latex.append(r"\end{enumerate}")

    latex.append(r"\section*{Minimized DFA}")
    latex.append(f"\\textbf{{States}}: $\\{{{', '.join(sorted(minimized_dfa.states))}\\}}$\\\\")
    latex.append(f"\\textbf{{Alphabet}}: $\\{{{', '.join(sorted(minimized_dfa.alphabet))}\\}}$\\\\")
    latex.append(f"\\textbf{{Start state}}: {minimized_dfa.start_state}\\\\")
    latex.append(f"\\textbf{{Final states}}: $\\{{{', '.join(sorted(minimized_dfa.final_states))}\\}}$")

    latex.append(r"\subsection*{Transition Table}")
    latex.append(r"\begin{tabular}{|c|c|c|}")
    latex.append(r"\hline")
    latex.append("State & a & b \\\\")
    latex.append(r"\hline")
    for state in sorted(minimized_dfa.transitions):
        a = minimized_dfa.transitions[state].get('a', '-')
        b = minimized_dfa.transitions[state].get('b', '-')
        latex.append(f"{state} & {a} & {b} \\\\")
    latex.append(r"\hline")
    latex.append(r"\end{tabular}")

    latex.append(r"\end{document}")
    return "\n".join(latex)
dfa = DFA(
    states={'1', '2', '3', '4', '5' , '6', '7'},
    alphabet={'a', 'b'},
    transitions={
        '1': {'a': '3', 'b': '2'},
        '2': {'a': '1', 'b': '4'},
        '3': {'a': '1', 'b': '5'},
        '4': {'a': '6', 'b': '5'},
        '5': {'a': '6', 'b': '4'},
        '6': {'a': '6', 'b': '6'},
        '7': {'a': '6', 'b': '6'}
    },
    start_state='1',
    final_states={'6'}
)

result = minimize(dfa)

print("\nMinimization Trace:\n")
print("\n".join(result["trace"]))

print("\nMinimized DFA:\n")
print(result["dfa"])
result = minimize(dfa)

print("\nMinimization Trace:\n")
print("\n".join(result["trace"]))

print("\nMinimized DFA:\n")
print(result["dfa"])
#  Convert result to LaTeX and save
latex_code = export_minimization_to_latex(result["trace"], result["dfa"])

with open("dfa_minimization_output.tex", "w", encoding="utf-8") as f:

    f.write(latex_code)

print("\nLaTeX output saved to 'dfa_minimization_output.tex'")