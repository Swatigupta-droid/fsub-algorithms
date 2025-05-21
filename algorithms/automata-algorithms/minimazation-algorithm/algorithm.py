from dfa import DFA
from input import DFAParser
import sys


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

"""dfa = DFA(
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
)"""

def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        DFAParser.show_help()
        sys.exit(0 if len(sys.argv) == 2 else 1)
    
    try:
        print(f"Loading DFA from: {sys.argv[1]}")
        dfa_components = DFAParser.parse_file(sys.argv[1])
        
        dfa = DFA(
            states=dfa_components['states'],
            alphabet=dfa_components['alphabet'],
            transitions=dfa_components['transitions'],
            start_state=dfa_components['start'],
            final_states=dfa_components['final']
        )
        
        print("\nOriginal DFA:")
        print(dfa)
        
        result = minimize(dfa)
        
        print("\nMinimization Trace:")
        print("\n".join(result["trace"]))
        
        print("\nMinimized DFA:")
        print(result["dfa"])
        
    except Exception as e:
        print(f"\nERROR: {str(e)}", file=sys.stderr)
        DFAParser.show_help()
        sys.exit(1)

if __name__ == "__main__":
    main()