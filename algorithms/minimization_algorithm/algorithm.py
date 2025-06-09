from typing import Dict, Set, List, Tuple, Optional, Any
from .dfa import DFA


def dfa_to_dot(dfa: DFA, state_labels: Optional[Dict[str, str]] = None) -> str:
    lines: List[str] = []
    lines.append("digraph G {")
    lines.append('    node [shape = box, style = "", label = "Start"] start;')

    i = 0
    stateN: Dict[str, int] = {}
    for state in dfa.states:
        shape = "ellipse"
        style = "filled" if state in dfa.final_states else ""
        label = state_labels[state] if state_labels and state in state_labels else state
        lines.append(f'    node [shape = {shape}, style = "{style}", label="{label}"] {i};')
        stateN[state] = i
        i += 1

    lines.append(f'    start -> {stateN[dfa.start_state]};')

    for src, transitions in dfa.transitions.items():
        for symbol, dst in transitions.items():
            lines.append(f'    {stateN[src]} -> {stateN[dst]} [label = "{symbol}"];')

    lines.append("}")
    return "\n".join(lines)


def find_unreachable_states(dfa: DFA) -> Dict[str, Any]:
    reachable: Set[str] = set()
    to_visit: List[str] = [dfa.start_state]

    while to_visit:
        current = to_visit.pop()
        if current not in reachable:
            reachable.add(current)
            for a in dfa.alphabet:
                next_state = dfa.transitions.get(current, {}).get(a)
                if next_state and next_state not in reachable:
                    to_visit.append(next_state)

    removed: List[str] = sorted(set(dfa.states) - reachable)

    reachable_states: List[str] = sorted(reachable)
    reachable_finals: Set[str] = dfa.final_states & reachable
    reachable_transitions: Dict[str, Dict[str, str]] = {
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


def minimize(dfa: DFA) -> Dict[str, Any]:
    traces: List[Tuple[str, str, str, str]] = []

    info = find_unreachable_states(dfa)
    states: List[str] = info["states"]
    finals: Set[str] = info["finals"]
    transitions: Dict[str, Dict[str, str]] = info["transitions"]
    removed: List[str] = info["removed"]

    pairs: List[Tuple[str, str]] = []
    marks: Set[Tuple[str, str]] = set()

    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            a, b = states[i], states[j]
            pairs.append((a, b))
            if (a in finals) != (b in finals):
                marks.add((a, b))
                traces.append((a, b, "eq:1", "Markiere Paare von Endzuständen und Nicht-Endzuständen."))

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
                    explanation = (
                        f"Markiere $\\{{{a},{b}\\}}$ wegen "
                        f"δ({a}, {sym}) = {to_a}, δ({b}, {sym}) = {to_b}, "
                        f"$\\{{{to_a},{to_b}\\}}$ markiert."
                    )
                    traces.append((a, b, f"eq:{step}", explanation))
                    step += 1
                    changed = True
                    break

    merged: List[str] = []
    parent: Dict[str, str] = {s: s for s in states}

    def find(x: str) -> str:
        while parent[x] != x:
            x = parent[x]
        return x

    for p, q in pairs:
        if (p, q) not in marks:
            rp = find(p)
            rq = find(q)
            if rp != rq:
                parent[rq] = rp
                merged.append(f"$\\{{{p}\\}}$ und $\\{{{q}\\}}$")

    groups: Dict[str, Set[str]] = {}
    for s in states:
        rep = find(s)
        if rep not in groups:
            groups[rep] = set()
        groups[rep].add(s)

    group_names: Dict[str, str] = {}
    for group in groups.values():
        name = ".".join(sorted(group))
        for s in group:
            group_names[s] = name

    new_states: Set[str] = set(group_names.values())
    new_start: str = group_names[dfa.start_state]
    new_finals: Set[str] = {group_names[s] for s in finals}
    new_transitions: Dict[str, Dict[str, str]] = {s: {} for s in new_states}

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
