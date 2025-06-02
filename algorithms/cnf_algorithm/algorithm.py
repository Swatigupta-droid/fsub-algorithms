import itertools
from collections import defaultdict
from .grammar import Grammar

def delete_epsilon(grammar, steps):

    empty_variables = set()
    new_productions = set()
    existing_productions = {
    (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }


    for key, value in grammar.rules.items():
        if ["ε"] in value:
            empty_variables.add(key)
            grammar.rules[key] = [v for v in value if v != ["ε"]] 

    for variable in empty_variables:
        for key, value in grammar.rules.items():
            new_words = []
            seen = set()
            for word in value:
                word_tuple = tuple(word)
                if word_tuple not in seen:
                    new_words.append(word)
                    seen.add(word_tuple)

                positions = [i for i, character in enumerate(word) if character == variable]

                for r in range(1, len(positions) + 1):
                    for subset in itertools.combinations(positions, r):
                        characters = word.copy()
                        for i in subset:
                            characters[i] = None
                        new_word = [ch for ch in characters if ch is not None]
                        if new_word:
                            new_word_tuple = tuple(new_word)
                            if new_word_tuple not in seen:
                                new_words.append(new_word)
                                seen.add(new_word_tuple)
                                candidate = (key, tuple(new_word))
                                if candidate not in existing_productions:
                                    new_productions.add(candidate)

            grammar.rules[key] = new_words
    steps.append(("Eliminieren von $ε$ Produktionen", grammar.copy(), new_productions))
    return grammar

def replace_terminals(grammar, steps):
    new_rules = dict()
    new_productions = set()
    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    for key, value in grammar.rules.items():
        new_words = []
        seen = set()
        for symbol in grammar.terminal_symbols:
            for word in value:
                if symbol in word and len(word) > 1:
                    rule_key = f"X_{symbol}"
                    new_rules.update({rule_key: [symbol]})
                    if (rule_key, (symbol,)) not in existing_productions:
                        new_productions.add((rule_key, (symbol,)))

                    new_word = []
                    for character in word:
                        if character == symbol:
                            new_word.append(f"X_{symbol}")
                        else:
                            new_word.append(character)
                    if (key, tuple(new_word)) not in existing_productions:
                        new_productions.add((key, tuple(new_word)))
                    new_words.append(new_word)
                else:
                    word_tuple = tuple(word)
                    if word_tuple not in seen:
                        seen.add(word_tuple)
        non_literal_words = seen.copy()
        for symbol in grammar.terminal_symbols:
            for word in seen:
                if symbol in word and len(word) > 1:
                    non_literal_words.remove(word)
        new_words.extend(list(non_literal_words))
        grammar.rules[key] = new_words
    grammar.rules.update(new_rules)
    grammar.variables.update(new_rules.keys())

    steps.append(("Einführung von Terminalregeln", grammar.copy(), new_productions))
    return grammar


def delete_chain_rules(grammar, steps):
    chain_map = {var: set() for var in grammar.variables}
    new_productions = set()
    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    for A in grammar.variables:
        to_process = [A]
        while to_process:
            B = to_process.pop()
            for rhs in grammar.rules.get(B, []):
                if len(rhs) == 1 and rhs[0] in grammar.variables:
                    C = rhs[0]
                    if C not in chain_map[A]:
                        chain_map[A].add(C)
                        to_process.append(C)

    for A in grammar.variables:
        existing = []
        seen = set()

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

    steps.append(("Eliminierung von Kettenregeln", grammar.copy(), new_productions))
    return grammar


def break_long_productions(grammar, steps):
    new_rules = defaultdict(list)
    new_variables = set(grammar.variables)
    old_variables = set(grammar.variables)
    new_variable_counter = 1
    pair_cache = {}
    new_productions = set()

    existing_productions = {
        (key, tuple(prod)) for key, rules in grammar.rules.items() for prod in rules
    }

    def is_old(var):
        return var in old_variables

    def get_or_create_pair(var1, var2):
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

            elif len(prod) == 4:
                x1 = get_or_create_pair(prod[0], prod[1])
                x2 = get_or_create_pair(prod[2], prod[3])
                new_rules[lhs].append([x1, x2])
                if (lhs, (x1, x2)) not in existing_productions:
                    new_productions.add((lhs, (x1, x2)))

            elif len(prod) == 3:
                candidates = [
                    (tuple(prod[:2]), [prod[2]]),
                    (tuple(prod[1:]), [prod[0]])
                ]

                def priority(pair):
                    a, b = pair
                    a_old, b_old = is_old(a), is_old(b)
                    if a_old and b_old:
                        return 0
                    elif not a_old and not b_old:
                        return 1
                    else:
                        return 2

                candidates.sort(key=lambda c: priority(c[0]))

                for (a, b), rest in candidates:
                    if (a, b) in pair_cache:
                        x = pair_cache[(a, b)]
                        new_rhs = [x] + rest
                        new_rules[lhs].append(new_rhs)
                        if (lhs, tuple(new_rhs)) not in existing_productions:
                            new_productions.add((lhs, tuple(new_rhs)))
                        break
                else:
                    a, b = candidates[0][0]
                    rest = candidates[0][1]
                    x = get_or_create_pair(a, b)
                    new_rhs = [x] + rest
                    new_rules[lhs].append(new_rhs)
                    if (lhs, tuple(new_rhs)) not in existing_productions:
                        new_productions.add((lhs, tuple(new_rhs)))
            else:
                raise NotImplementedError("Rules > 4 are not supported")

    new_grammar = Grammar(
    variables=new_variables,
    terminal_symbols=grammar.terminal_symbols,
    start_variable=grammar.start_variable,
    rules=new_rules
    )
    steps.append(("Eliminierung von Produktionen mit |r| > 2", new_grammar.copy(), new_productions))
    return new_grammar



    

def convert_to_cnf(grammar):
    
    steps = []

    new_grammar = delete_epsilon(grammar, steps)
    new_grammar = replace_terminals(new_grammar, steps)
    new_grammar = delete_chain_rules(new_grammar, steps)
    new_grammar = break_long_productions(new_grammar, steps)

    for var, prods in new_grammar.rules.items():
        pretty_prods = [''.join(prod) for prod in prods]
        print(f"{var} → {' | '.join(sorted(pretty_prods))}")
    
    return new_grammar, steps

