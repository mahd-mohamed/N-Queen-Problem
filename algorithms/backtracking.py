# algorithms/backtracking.py
"""
Backtracking Search Algorithm for N-Queens Problem.

This algorithm systematically explores the solution space by placing queens
one column at a time and backtracking when a conflict is detected.
Guarantees finding a solution if one exists.

Representation: board[col] = row (queen in column 'col' is at row 'row')
"""

import time
from typing import Optional, List, Callable


def solve_n_queens(n: int, visualize_callback: Optional[Callable] = None, 
                   delay: float = 0.0) -> Optional[List[int]]:
    """
    Solve N-Queens problem using backtracking search.
    
    Args:
        n: Board size (number of queens)
        visualize_callback: Optional callback function(board_state, action, col, row)
        delay: Delay in seconds between visualization updates
        
    Returns:
        Solution as a list where board[col] = row, or None if no solution
    """
    # Board representation: board[col] = row (queen position in each column)
    board = [-1] * n
    solutions = []
    
    # Track occupied rows and diagonals for O(1) conflict checking
    # FIXED: Renamed 'cols' to 'occupied_rows' for clarity (it tracks rows, not columns)
    occupied_rows = set()  # Rows already occupied by queens
    diag1 = set()  # Main diagonal: row + col (constant)
    diag2 = set()  # Anti-diagonal: row - col (constant)

    def _call_vis(action=None, col=None, row=None):
        """Helper to call visualization callback safely."""
        if visualize_callback:
            try:
                visualize_callback(board.copy(), action=action, col=col, row=row)
            except TypeError:
                # Fallback for callbacks that don't support action/col/row parameters
                visualize_callback(board.copy())
            if delay:
                time.sleep(delay)

    def backtrack(col: int) -> bool:
        """
        Recursive backtracking function.
        
        Args:
            col: Current column to place a queen in
            
        Returns:
            True if a solution was found, False otherwise
        """
        # Base case: all columns filled, solution found
        if col == n:
            # Visualize final solution
            for c in range(n):
                _call_vis(action="place_confirm", col=c, row=board[c])
            _call_vis(action=None)
            solutions.append(board.copy())
            return True

        # Try placing queen in each row of current column
        for row in range(n):
            # Check for conflicts: same row, same diagonal, or same anti-diagonal
            if row in occupied_rows or (row + col) in diag1 or (row - col) in diag2:
                continue  # Conflict detected, skip this row

            # Place queen and update conflict tracking sets
            board[col] = row
            occupied_rows.add(row)
            diag1.add(row + col)
            diag2.add(row - col)
            _call_vis(action="place_temp", col=col, row=row)

            # Recursively try next column
            if backtrack(col + 1):
                return True  # Solution found, propagate success

            # Backtrack: remove queen and restore state
            _call_vis(action="remove", col=col, row=row)
            occupied_rows.remove(row)
            diag1.remove(row + col)
            diag2.remove(row - col)
            board[col] = -1
            _call_vis(action=None)

        return False  # No valid row found in this column

    # Start backtracking from column 0
    backtrack(0)
    return solutions[0] if solutions else None
