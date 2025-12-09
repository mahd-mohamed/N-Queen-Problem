# algorithms/best_first.py
"""
Best-First Search Algorithm for N-Queens Problem.

This algorithm uses a heuristic-based approach to guide the search.
It evaluates board configurations using a conflict count heuristic and
prioritizes moves that reduce conflicts. Uses random restarts when stuck.

Representation: state[col] = row (queen in column 'col' is at row 'row')
"""

import random
import time
from typing import Optional, List, Callable
from utils.helpers import count_conflicts, random_state
import matplotlib.pyplot as plt
import os

def plot_best_first_progress(history, n):
    """
    Draw and save the performance graph of Best-First algorithm progress.
    
    history: list of tuples (iteration, conflicts, depth, heuristic)
    save_path: path to save the PNG image
    """

    iterations = [h[0] for h in history]
    conflicts  = [h[1] for h in history]

    plt.figure(figsize=(12, 6))

    plt.plot(iterations, conflicts, label="Conflicts", linewidth=2)

    plt.title(f"Best-First Search n={n}")
    plt.xlabel("Iteration")
    plt.ylabel("Value")
    plt.legend()
    plt.grid(True)

    # Detect script directory safely
    try:
        base_dir = os.path.dirname(__file__)
    except:
        base_dir = os.getcwd()  # fallback (e.g. Jupyter)

    plot_path = os.path.join(base_dir, "graphs", f"best_first_progress_n{n}.png")
    plt.tight_layout()
    plt.savefig(plot_path, dpi=300)
    plt.close()

def hybrid_heuristic(state: List[int], depth: int) -> int:
    """
    Calculate the heuristic value for a given state using:
        H = conflicts + depth

    Args:
        state (List[int]): The N-Queens state.
        depth (int): The move depth (number of steps taken from initial state).

    Returns:
        int: The heuristic value.
    """
    conflicts = count_conflicts(state)
    return conflicts + depth


def best_first_solve(n: int, visualize_callback: Optional[Callable] = None, 
                     delay: float = 0.0, max_iters: int = 20000) -> Optional[List[int]]:
    """
    Solve N-Queens problem using best-first search with conflict heuristic.
    
    The algorithm:
    1. Starts with a random state
    2. Identifies the most conflicting column
    3. Moves that column's queen to the row that minimizes conflicts
    4. Performs random restart if no improvement is possible
    
    Args:
        n: Board size (number of queens)
        visualize_callback: Optional callback function(board_state, action, col, row)
        delay: Delay in seconds between visualization updates
        max_iters: Maximum iterations before giving up
        
    Returns:
        Solution as a list where board[col] = row, or None if no solution found
    """
    # Start with random initial state
    state = random_state(n)
    if visualize_callback:
        # UNIFIED: Show initial state
        visualize_callback(state, action=None)
        if delay:
            time.sleep(delay)

    history = [] 

    for iteration in range(max_iters):
        depth = iteration  # depth = number of steps

        cur_conflicts = count_conflicts(state)
        h_value = hybrid_heuristic(state, depth)

        # Save progress for plotting later
        history.append((iteration, cur_conflicts, depth, h_value))

        # Solution found (zero conflicts)
        if cur_conflicts == 0:
            # Save fitness plot to file
            plot_best_first_progress(history, n)
            if visualize_callback:
                # UNIFIED: Confirm solution with place_confirm effect
                visualize_callback(state, action="place_confirm")
            return state

        # Compute conflict contribution per column (heuristic evaluation)
        # This helps identify which column's queen is causing most conflicts
        col_conflict_scores = []
        for col in range(n):
            conflict_contrib = 0
            # Count conflicts involving this column's queen
            for other_col in range(n):
                if col == other_col:
                    continue
                # Check if queens in these columns attack each other
                if (state[col] == state[other_col] or 
                    abs(state[col] - state[other_col]) == abs(col - other_col)):
                    conflict_contrib += 1
            col_conflict_scores.append((conflict_contrib, col))

        # Select the most conflicting column (best-first: prioritize worst problem)
        # If multiple columns have same max conflict, choose randomly
        max_conflict = max(col_conflict_scores)[0]
        conflicting_cols = [col for score, col in col_conflict_scores 
                           if score == max_conflict]
        selected_col = random.choice(conflicting_cols)

        # Find the best row for the selected column (greedy local improvement)
        best_row = state[selected_col]
        best_conflicts = cur_conflicts
        
        for row in range(n):
            if row == state[selected_col]:
                continue  # Skip current position
            
            # Evaluate moving queen to this row
            test_state = state.copy()
            test_state[selected_col] = row
            test_conflicts = count_conflicts(test_state)
            
            if test_conflicts < best_conflicts:
                best_conflicts = test_conflicts
                best_row = row

        # Apply best move if it improves the state
        if best_conflicts < cur_conflicts:
            # UNIFIED: Show temporary placement before confirming
            old_row = state[selected_col]
            state[selected_col] = best_row
            if visualize_callback:
                # Show the move being made
                visualize_callback(state, action="place_temp", 
                                 col=selected_col, row=best_row)
                if delay:
                    time.sleep(delay)
                # Confirm the move
                visualize_callback(state, action=None)
                if delay:
                    time.sleep(delay)
        else:
            # Stuck in local optimum -> random restart
            # UNIFIED: Show restart effect (clear and redraw)
            old_state = state.copy()
            state = random_state(n)
            if visualize_callback:
                # Show removal of old queens (visual effect)
                for col in range(n):
                    if old_state[col] != state[col]:
                        visualize_callback(old_state, action="remove", 
                                         col=col, row=old_state[col])
                if delay:
                    time.sleep(delay * 0.5)
                # Show new random state
                visualize_callback(state, action=None)
                if delay:
                    time.sleep(delay)

    return None  # No solution found within iteration limit


# Alias for backward compatibility (if needed)
# greedy_solve = best_first_solve
