"""
Utility functions for N-Queens problem solvers.

This module provides common helper functions used across different algorithms
to ensure consistency and reduce code duplication.
"""

import random
from typing import List


def count_conflicts(state: List[int], row_weight: int = 1, diag_weight: int = 1,diagonal_distance: bool = False) -> int:
    """
    Count the number of attacking queen pairs in the given state.
    
    Two queens attack each other if they are:
    - In the same row (state[i] == state[j])
    - On the same diagonal (abs(state[i] - state[j]) == abs(i - j))
    
    Args:
        state: List where state[col] = row (queen position in each column)
        row_weight: Weight for row conflicts
        diag_weight: Weight for diagonal conflicts
        diagonal_distance: Whether to use diagonal distance for diagonal conflicts
        
    Returns:
        Number of attacking queen pairs
    """
    n = len(state)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            # Same row conflict
            if state[i] == state[j]:
                conflicts += row_weight
            # Diagonal conflict: difference in rows equals difference in columns
            if abs(state[i] - state[j]) == abs(i - j):
                if diagonal_distance:
                    conflicts += diag_weight * abs(state[i] - state[j])
                else:
                    conflicts += diag_weight
    return conflicts


def random_state(n: int) -> List[int]:
    """
    Generate a random initial state for N-Queens problem.
    
    Ensures one queen per column (constraint satisfied) with random row placement.
    
    Args:
        n: Board size (number of queens)
        
    Returns:
        Random state as a list where state[col] = row
    """
    return [random.randint(0, n - 1) for _ in range(n)]


def is_valid_solution(state: List[int]) -> bool:
    """
    Check if a state is a valid solution (no conflicts).
    
    Args:
        state: List where state[col] = row
        
    Returns:
        True if state has zero conflicts (valid solution), False otherwise
    """
    return count_conflicts(state) == 0
