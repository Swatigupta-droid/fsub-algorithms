from .dfa import DFA

def dfa_to_dot(dfa, state_labels=None):
    lines = []
    lines.append("digraph G {")
    lines.append('    node [shape = box, style = "", label = "Start"] start;')

    i = 0
    stateN = {}
    for state in dfa.states:
        shape = "ellipse"
        style = "filled" if state in dfa.final_states else ""
        label = state_labels[state] if state_labels and state in state_labels else state
        lines.append(f'    node [shape = {shape}, style = "{style}", label="{label}"] {i};')
        stateN[state] = i
        i = i + 1

    lines.append(f'    start -> {stateN[dfa.start_state]};')

    for src, transitions in dfa.transitions.items():
        for symbol, dst in transitions.items():
            lines.append(f'    {stateN[src]} -> {stateN[dst]} [label = "{symbol}"];')

    lines.append("}")
    return "\n".join(lines)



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
    traces = []

    # finding unreachable states
    info = find_unreachable_states(dfa)
    states = info["states"]
    finals = info["finals"]
    transitions = info["transitions"]
    removed = info["removed"]


    # final, non-final pairs
    pairs = []
    marks = set()
    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            a, b = states[i], states[j]
            pairs.append((a, b))
            if (a in finals) != (b in finals):
                marks.add((a, b))
                explanation = f"Markiere Paare von Endzust\u00e4nden und Nicht-Endzust\u00e4nden."
                traces.append((a, b, "eq:1", explanation))

    # next steps
    changed = True
    step = 2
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
                    explanation = f"Markiere $\\{{{a},{b}\\}}$ wegen \u03b4({a}, {sym}) = {to_a}, \u03b4({b}, {sym}) = {to_b}, $\\{{{to_a},{to_b}\\}}$ markiert."
                    traces.append((a, b, f"eq:{step}", explanation))
                    step += 1
                    changed = True
                    break

    # finding equivalent states
    merged =[]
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
                trace = f"$\\{{{p}\\}}$ und $\\{{{q}\\}}$"
                merged.append(trace)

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
        name = ".".join(sorted(group))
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
        "states": states,
        "traces": traces,
        "removed": removed,
        "merged": merged,
        "minimized_dfa": minimized_dfa
    }

