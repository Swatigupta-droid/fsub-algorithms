from grammar import Grammar

def delete_epsilon(grammar):

    empty_variables = set()

    for key, value in grammar.rules.items():
        if "ε" in value:
            empty_variables.add(key)
            grammar.rules[key].remove("ε")

    for variable in empty_variables:
        for key, value in grammar.rules.items():
            new_words = set()
            for word in value:
                if variable in word:
                    new_word = list(word)
                    new_word[word.find(variable)] = ""
                    new_words.add("".join(new_word))
            grammar.rules[key] = value.union(new_words)

    # return grammar

def convert_to_cnf(grammar):

    new_grammar = delete_epsilon(grammar)
    
    #three other steps

    return new_grammar


                

grammar = Grammar(
    variables = {"S", "A", "B"},
    terminal_symbols = {"a", "b"},
    rules = {"S": {"aABC"},
            "A": {"AA", "ε"},
            "B": {"BbA", "ε"},
            "C": {"CAc", "ε"}
    },
    start_variable = "S"
)

result = convert_to_cnf(grammar)
print(result.rules)

