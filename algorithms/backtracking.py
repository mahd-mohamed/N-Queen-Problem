# algorithms/backtracking.py

def solve_n_queens(n, visualize_callback=None, delay=0.0):
    """
    Backtracking N-Queens with visualization callbacks.
    visualize_callback(board_state, action=None, col=None, row=None)
      - action: "place_temp", "place_confirm", "remove", or None
    delay: seconds to sleep after each callback
    Returns the first found solution as list or None.
    """
    import time

    board = [-1] * n
    solutions = []
    cols, diag1, diag2 = set(), set(), set()

    def _call_vis(action=None, col=None, row=None):
        if visualize_callback:
            try:
                visualize_callback(board.copy(), action=action, col=col, row=row)
            except TypeError:
                visualize_callback(board.copy())
            if delay:
                time.sleep(delay)

    def backtrack(col):
        if col == n:
            # Found a complete solution: animate confirmation for each column
            for c in range(n):
                _call_vis(action="place_confirm", col=c, row=board[c])
            # final draw (state already contains full solution)
            _call_vis(action=None)
            solutions.append(board.copy())
            return True

        for row in range(n):
            if row in cols or (row + col) in diag1 or (row - col) in diag2:
                continue

            # tentative place
            board[col] = row
            cols.add(row); diag1.add(row + col); diag2.add(row - col)

            # visualization: tentative (translucent) placement
            _call_vis(action="place_temp", col=col, row=row)

            # continue deeper
            if backtrack(col + 1):
                return True

            # about to remove (backtrack) -> show remove effect
            _call_vis(action="remove", col=col, row=row)

            # actually remove
            cols.remove(row); diag1.remove(row + col); diag2.remove(row - col)
            board[col] = -1

            # show cleared board after removal
            _call_vis(action=None)

        return False

    backtrack(0)
    return solutions[0] if solutions else None
