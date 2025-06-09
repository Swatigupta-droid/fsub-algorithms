import itertools
from collections import defaultdict
from typing import List, Set, Dict, Tuple, Any
from .grammar import Grammar

Step = Tuple[str, Grammar, Set[Tuple[str, Tuple[str, ...]]]]

def delete_epsilon(grammar: Grammar, steps: List[Step]) -> Grammar:
    empty_variables: Set[str] = set()
    new_productions: Set[Tuple[str, Tuple[str, ...]]] = set()
    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    for key, value in grammar.rules.items():
        if ["ε"] in value:
            empty_variables.add(key)
            grammar.rules[key] = [v for v in value if v != ["ε"]]

    for variable in empty_variables:
        for key, value in grammar.rules.items():
            new_words: List[List[str]] = []
            seen: Set[Tuple[str, ...]] = set()
            for word in value:
                word_tuple = tuple(word)
                if word_tuple not in seen:
                    new_words.append(word)
                    seen.add(word_tuple)

                positions = [i for i, ch in enumerate(word) if ch == variable]
                for r in range(1, len(positions) + 1):
                    for subset in itertools.combinations(positions, r):
                        chars = word.copy()
                        for i in subset:
                            chars[i] = None
                        new_word = [ch for ch in chars if ch is not None]
                        if new_word:
                            new_word_tuple = tuple(new_word)
                            if new_word_tuple not in seen:
                                new_words.append(new_word)
                                seen.add(new_word_tuple)
                                if (key, new_word_tuple) not in existing_productions:
                                    new_productions.add((key, new_word_tuple))
            grammar.rules[key] = new_words
    steps.append(("Eliminieren von $ε$ Produktionen:", grammar.copy(), new_productions))

    return grammar


def replace_terminals(grammar: Grammar, steps: List[Step]) -> Grammar:
    new_rules: Dict[str, List[List[str]]] = {}
    new_productions: Set[Tuple[str, Tuple[str, ...]]] = set()
    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    for key, value in grammar.rules.items():
        new_words: List[List[str]] = []
        for word in value:
            new_word: List[str] = []
            for character in word:
                
                if isinstance(character, str) and character in grammar.terminal_symbols and len(word) > 1:
                    rule_key = f"X_{character}"
                    new_rules[rule_key] = [[character]]
                    if (rule_key, (character,)) not in existing_productions:
                        new_productions.add((rule_key, (character,)))
                    new_word.append(rule_key)
                else:
                    new_word.append(character)

            if (key, tuple(new_word)) not in existing_productions:
                new_productions.add((key, tuple(new_word)))
            new_words.append(new_word)

        grammar.rules[key] = new_words

    grammar.rules.update(new_rules)
    grammar.variables.update(new_rules.keys())

    steps.append(("Einführung von Terminalregeln:", grammar.copy(), new_productions))
    return grammar


def delete_chain_rules(grammar: Grammar, steps: List[Step]) -> Grammar:
    chain_map: Dict[str, Set[str]] = {var: set() for var in grammar.variables}
    new_productions: Set[Tuple[str, Tuple[str, ...]]] = set()
    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    for A in grammar.variables:
        to_process: List[str] = [A]
        while to_process:
            B = to_process.pop()
            for rhs in grammar.rules.get(B, []):
                if len(rhs) == 1 and rhs[0] in grammar.variables:
                    C = rhs[0]
                    if C not in chain_map[A]:
                        chain_map[A].add(C)
                        to_process.append(C)

    for A in grammar.variables:
        existing: List[List[str]] = []
        seen: Set[Tuple[str, ...]] = set()

        for rule in grammar.rules[A]:
            if not (len(rule) == 1 and rule[0] in grammar.variables):
                existing.append(rule)
                seen.add(tuple(rule))

        for B in chain_map[A]:
            for rule in grammar.rules.get(B, []):
                if not (len(rule) == 1 and rule[0] in grammar.variables):
                    key = tuple(rule)
                    if key not in seen:
                        existing.append(rule)
                        seen.add(key)
                        if (A, key) not in existing_productions:
                            new_productions.add((A, key))

        grammar.rules[A] = existing

    steps.append(("Eliminierung von Kettenregeln:", grammar.copy(), new_productions))
    return grammar


def break_long_productions(grammar: Grammar, steps: List[Step]) -> Grammar:
    new_rules: Dict[str, List[List[str]]] = defaultdict(list)
    new_variables: Set[str] = set(grammar.variables)
    pair_cache: Dict[Tuple[str, str], str] = {}
    new_productions: Set[Tuple[str, Tuple[str, ...]]] = set()

    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    def get_or_create_pair(var1: str, var2: str) -> str:
        pair = (var1, var2)
        if pair in pair_cache:
            return pair_cache[pair]
        new_var = f"X_{{{var1}{var2}}}"
        pair_cache[pair] = new_var
        new_rules[new_var].append([var1, var2])
        new_variables.add(new_var)
        if (new_var, (var1, var2)) not in existing_productions:
            new_productions.add((new_var, (var1, var2)))
        return new_var

    for lhs, productions in grammar.rules.items():
        for prod in productions:
            if len(prod) <= 2:
                new_rules[lhs].append(prod)
            else:
                first_part = prod[0]
                rest = prod[1:]
                x = get_or_create_pair(rest[-2], rest[-1])
                for i in range(len(rest) - 3, -1, -1):
                    x = get_or_create_pair(rest[i], x)
                new_rules[lhs].append([first_part, x])
                if (lhs, (first_part, x)) not in existing_productions:
                    new_productions.add((lhs, (first_part, x)))

    new_grammar = Grammar(
        variables=new_variables,
        terminal_symbols=grammar.terminal_symbols,
        start_variable=grammar.start_variable,
        rules=new_rules
    )

    steps.append(("Eliminierung von Produktionen mit $|r| > 2$:", new_grammar, new_productions))
    return new_grammar


def convert_to_cnf(grammar: Grammar) -> Tuple[Grammar, List[Step]]:
    steps: List[Step] = []
    grammar = delete_epsilon(grammar, steps)
    grammar = replace_terminals(grammar, steps)
    grammar = delete_chain_rules(grammar, steps)
    grammar = break_long_productions(grammar, steps)

    for var, prods in grammar.rules.items():
        readable = [''.join(p) for p in prods]
        print(f"{var} → {' | '.join(sorted(readable))}")

    return grammar, steps
