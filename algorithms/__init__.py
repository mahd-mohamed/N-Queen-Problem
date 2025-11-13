from .backtracking import solve_n_queens as backtracking_solve
from .best_first import best_first_solve, greedy_solve
from .hill_climbing import hill_climb_solve
from .cultural import cultural_solve

# Export both best_first_solve (new name) and greedy_solve (backward compatibility)
__all__ = ["backtracking_solve", "best_first_solve", "greedy_solve", 
           "hill_climb_solve", "cultural_solve"]
