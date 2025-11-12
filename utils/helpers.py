import random

def count_conflicts(state):
    """Return number of attacking queen pairs given state list."""
    n = len(state)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            if state[i] == state[j] or abs(state[i] - state[j]) == abs(i - j):
                conflicts += 1
    return conflicts

def random_state(n):
    """Random state: one queen per column, random row for each column."""
    return [random.randint(0, n - 1) for _ in range(n)]
