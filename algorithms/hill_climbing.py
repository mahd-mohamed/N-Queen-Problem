# algorithms/hill_climbing.py
"""
Hill-Climbing Search Algorithm for N-Queens Problem.

This is a local search algorithm that iteratively moves to the best neighboring
state (configuration with fewer conflicts). Uses random restarts to escape
local optima where no better neighbor exists.

Representation: state[col] = row (queen in column 'col' is at row 'row')
"""

import random
import time
from typing import Optional, List, Callable, Tuple
from utils.helpers import count_conflicts, random_state
import matplotlib.pyplot as plt
import os

def plot_hill_climbing_performance(best_history, avg_history, worst_history, n):
    """
    Plot performance of Hill Climbing algorithm.
    
    Args:
        best_history: List of best conflict counts per iteration
        avg_history: List of average conflict counts per iteration
        worst_history: List of worst conflict counts per iteration
        n: board size (N)
    """
    plt.figure(figsize=(10, 6))
    plt.plot(best_history, label="Minimum Conflicts", color="green")
    plt.plot(avg_history, label="Average Conflicts ", color="blue")
    plt.plot(worst_history, label="Maximum Conflicts", color="red")
    plt.title(f"Hill Climbing Performance for N={n}")
    plt.xlabel("Iterations")
    plt.ylabel("Number of Conflicts")
    plt.legend()
    plt.grid(True)

    # Detect script directory safely
    try:
        base_dir = os.path.dirname(__file__)
    except:
        base_dir = os.getcwd()  # fallback (e.g. Jupyter)

    plot_path = os.path.join(base_dir, "graphs", f"hill_climbing_progress_n{n}.png")
    plt.tight_layout()
    plt.savefig(plot_path, dpi=300)
    plt.close()

def hill_climb_solve(n: int, visualize_callback: Optional[Callable] = None,
                     delay: float = 0.0, max_restarts: int = 100, 
                     max_iters: int = 500) -> Optional[List[int]]:
    """
    Solve N-Queens problem using hill-climbing with random restarts.
    
    Algorithm:
    1. Start with random state
    2. Generate all neighbors (move one queen to different row)
    3. Move to best neighbor (lowest conflict count)
    4. If no better neighbor exists (local optimum), restart with new random state
    5. Repeat until solution found or max restarts reached
    
    Args:
        n: Board size (number of queens)
        visualize_callback: Optional callback function(board_state, action, col, row)
        delay: Delay in seconds between visualization updates
        max_restarts: Maximum number of random restarts
        max_iters: Maximum iterations per restart
        
    Returns:
        Solution as a list where board[col] = row, or None if no solution found
    """

    best_history = []
    avg_history = []
    worst_history = []

    for restart in range(max_restarts):
        # Initialize with random state
        state = random_state(n)
        if visualize_callback:
            # UNIFIED: Show initial/restart state
            visualize_callback(state, action=None)
            if delay:
                time.sleep(delay)

        for iteration in range(max_iters):
            cur_conflicts = count_conflicts(state)
            
            # Solution found (zero conflicts)
            if cur_conflicts == 0:
                if visualize_callback:
                    # UNIFIED: Confirm solution with place_confirm effect
                    visualize_callback(state, action="place_confirm")
                plot_hill_climbing_performance(best_history, avg_history, worst_history, n)
                return state

            # Generate and evaluate all neighbors
            # Neighbor: move one queen to a different row in its column
            best_neighbor = None
            best_conflicts = cur_conflicts
            best_move: Optional[Tuple[int, int]] = None  # (column, row)
            
            conflicts_list = []
            for col in range(n):
                for row in range(n):
                    if row == state[col]:
                        continue  # Skip current position
                    
                    # Create neighbor by moving queen in column 'col' to row 'row'
                    neighbor = state.copy()
                    neighbor[col] = row
                    neighbor_conflicts = count_conflicts(neighbor)
                    conflicts_list.append(neighbor_conflicts)
                    
                    # Track best neighbor (steepest ascent)
                    if neighbor_conflicts < best_conflicts:
                        best_conflicts = neighbor_conflicts
                        best_neighbor = neighbor
                        best_move = (col, row)

            if conflicts_list:
                best_history.append(min(conflicts_list))
                avg_history.append(sum(conflicts_list) / len(conflicts_list))
                worst_history.append(max(conflicts_list))
            # Check if we're stuck in local optimum
            if best_neighbor is None:
                # No better neighbor exists -> restart with new random state
                # UNIFIED: Show that we're stuck (visual feedback)
                if visualize_callback:
                    # Briefly show current state before restart
                    visualize_callback(state, action=None)
                    if delay:
                        time.sleep(delay * 0.5)
                break

            # Move to best neighbor
            # UNIFIED: Show move with place_temp then confirm
            old_row = state[best_move[0]] if best_move else None
            state = best_neighbor
            if visualize_callback and best_move:
                col, row = best_move
                # Show removal of old position if different
                if old_row is not None and old_row != row:
                    visualize_callback(state, action="remove", col=col, row=old_row)
                    if delay:
                        time.sleep(delay * 0.3)
                # Show tentative move
                visualize_callback(state, action="place_temp", col=col, row=row)
                if delay:
                    time.sleep(delay)
                # Confirm as current state
                visualize_callback(state, action=None)
                if delay:
                    time.sleep(delay)

    return None  # No solution found after all restarts
