class DFA:
  def __init__(self, states, alphabet, transitions, start_state, accept_states):
    
    self.states = states
    self.alphabet = alphabet
    self.transitions = transitions
    self.start_state = start_state
    self.accept_states = accept_states

  def __str__(self):
        return f'states: {self.states}, \n alphabet: {self.alphabet}, \n transitions: {self.transitions}, \n start state: {self.start_state}, \n accept states: {self.accept_states}'

