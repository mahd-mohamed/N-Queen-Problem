# ui/main_tkinter.py
"""
Tkinter-based UI for N-Queens Problem Solver.

This module provides a graphical user interface for solving the N-Queens problem
using multiple algorithms: Backtracking, Best-First Search, Hill-Climbing, and Cultural Algorithm.
"""

import tkinter as tk
from tkinter import ttk, messagebox, PhotoImage
import threading
import os
import sys
import time
from typing import Optional, List, Callable

# Add parent directory to path to allow importing algorithms module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms import backtracking_solve, best_first_solve, hill_climb_solve, cultural_solve
from utils.helpers import count_conflicts


class NQueensUI:
    """
    Main UI class for N-Queens Problem Solver.
    
    Features:
    - Dynamic board size selection (N)
    - Multiple algorithm selection
    - Real-time solution visualization
    """
    
    CELL_SIZE = 64  # Base cell size in pixels
    MIN_N = 4  # Minimum board size
    MAX_N = 20  # Maximum board size (can be increased but may be slow)

    def __init__(self, root: tk.Tk):
        """
        Initialize the N-Queens UI.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        root.title("N-Queens Problem Solver - Multi Algorithm")
        # IMPROVED: Allow window resizing for better user experience
        root.resizable(True, True)
        # Set minimum window size to prevent UI breaking
        root.minsize(500, 400)
        
        # Variables
        self.n_var = tk.IntVar(value=8)
        self.alg_var = tk.StringVar(value="Backtracking")
        self.is_solving = False  # Track if algorithm is currently running
        self.FIXED_DELAY = 0.02  # Fixed visualization delay in seconds
        
        # Solution tracking for multiple solutions
        self.all_solutions: List[List[int]] = []  # Store all found solutions
        self.current_solution_idx = 0  # Current solution being viewed
        
        # Try to load queen image (optional)
        self.queen_image: Optional[PhotoImage] = None
        img_path = os.path.join(os.path.dirname(__file__), "..", "assets", "queen.png")
        img_path = os.path.normpath(img_path)
        if os.path.exists(img_path):
            try:
                self.queen_image = PhotoImage(file=img_path)
            except Exception:
                self.queen_image = None

        # Control panel
        control_frame = ttk.Frame(root)
        control_frame.pack(padx=8, pady=6, anchor="w")

        # Board size selector
        ttk.Label(control_frame, text="Board Size (N):").pack(side="left")
        n_spinbox = ttk.Spinbox(control_frame, from_=self.MIN_N, to=self.MAX_N, 
                               textvariable=self.n_var, width=5, 
                               command=self._on_n_changed)
        n_spinbox.pack(side="left", padx=4)
        # Also bind to changes when typing
        n_spinbox.bind('<Return>', lambda e: self._on_n_changed())

        # Algorithm selector
        ttk.Label(control_frame, text="Algorithm:").pack(side="left", padx=(8, 0))
        # IMPROVED: Changed "Greedy" to "Best-First" to match requirements
        alg_menu = ttk.OptionMenu(control_frame, self.alg_var, self.alg_var.get(),
                                  "Backtracking", "Best-First", "Hill-Climb", "Cultural")
        alg_menu.pack(side="left")

        # Buttons
        self.solve_button = ttk.Button(control_frame, text="Solve", command=self.start)
        self.solve_button.pack(side="left", padx=6)
        ttk.Button(control_frame, text="Clear", command=self.clear_board).pack(side="left")
        
        # Solution navigation controls (initially hidden)
        nav_frame = ttk.Frame(root)
        # Don't pack initially - will be shown only when multiple solutions are found
        
        self.prev_button = ttk.Button(nav_frame, text="◄ Previous", command=self._prev_solution, state="disabled")
        self.prev_button.pack(side="left", padx=4)
        
        self.solution_label = ttk.Label(nav_frame, text="Solution 0 of 0")
        self.solution_label.pack(side="left", padx=8)
        
        self.next_button = ttk.Button(nav_frame, text="Next ►", command=self._next_solution, state="disabled")
        self.next_button.pack(side="left", padx=4)
        
        self.nav_frame = nav_frame
        # Frame is not packed initially - will be shown when needed

        # IMPROVED: Create scrollable frame for canvas to handle overflow
        canvas_frame = ttk.Frame(root)
        canvas_frame.pack(padx=8, pady=8, fill=tk.BOTH, expand=True)
        
        # Create scrollbars and store references
        self.h_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        self.v_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        
        # Initialize canvas with dynamic size based on initial N
        initial_n = self.n_var.get()
        initial_size = self._calculate_canvas_size(initial_n)
        self.canvas = tk.Canvas(canvas_frame, 
                               width=min(initial_size[0], 800),  # Max width for initial view
                               height=min(initial_size[1], 600),  # Max height for initial view
                               bg="#f3f3f3", highlightthickness=0,
                               xscrollcommand=self.h_scrollbar.set,
                               yscrollcommand=self.v_scrollbar.set,
                               scrollregion=(0, 0, initial_size[0], initial_size[1]))
        
        # Configure scrollbars
        self.h_scrollbar.config(command=self.canvas.xview)
        self.v_scrollbar.config(command=self.canvas.yview)
        
        # Pack scrollbars and canvas
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # IMPROVED: Enable mouse wheel scrolling for better UX
        def _on_mousewheel(event):
            """Handle mouse wheel scrolling."""
            if event.delta:
                self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            else:
                if event.num == 4:  # Linux/Unix scroll up
                    self.canvas.yview_scroll(-1, "units")
                elif event.num == 5:  # Linux/Unix scroll down
                    self.canvas.yview_scroll(1, "units")
        
        # Bind mouse wheel events (Windows/Mac and Linux)
        self.canvas.bind("<MouseWheel>", _on_mousewheel)
        self.canvas.bind("<Button-4>", _on_mousewheel)
        self.canvas.bind("<Button-5>", _on_mousewheel)
        
        # Also bind to canvas frame for better scrolling area
        canvas_frame.bind("<MouseWheel>", _on_mousewheel)
        canvas_frame.bind("<Button-4>", _on_mousewheel)
        canvas_frame.bind("<Button-5>", _on_mousewheel)
        
        # Draw initial empty board
        self.draw_board([-1] * initial_n)

        # Status bar
        self.status = ttk.Label(root, text="Ready - Select algorithm and click Solve", 
                               relief=tk.SUNKEN, anchor="w")
        self.status.pack(fill="x", padx=8, pady=(0, 8))

    def _calculate_canvas_size(self, n: int) -> tuple:
        """
        Calculate canvas size based on board size N.
        
        Args:
            n: Board size
            
        Returns:
            Tuple of (width, height) in pixels
        """
        cell = self.CELL_SIZE
        size = cell * n
        margin = 28
        total_w = size + margin * 2
        total_h = size + margin * 2
        return (total_w, total_h)

    def _on_n_changed(self):
        """Handle board size change - redraw empty board."""
        if not self.is_solving:
            n = self.n_var.get()
            if n < self.MIN_N:
                messagebox.showwarning("Invalid N", f"N must be at least {self.MIN_N}.")
                self.n_var.set(self.MIN_N)
                return
            if n > self.MAX_N:
                messagebox.showwarning("Invalid N", 
                                     f"N is limited to {self.MAX_N} for performance. "
                                     "Larger values may cause the UI to freeze.")
                self.n_var.set(self.MAX_N)
                return
            
            # Update canvas scroll region and redraw empty board
            canvas_size = self._calculate_canvas_size(n)
            # Update scroll region to allow scrolling for large boards
            self.canvas.config(scrollregion=(0, 0, canvas_size[0], canvas_size[1]))
            # Update viewport size (visible area)
            viewport_width = min(canvas_size[0], self.root.winfo_width() - 50)
            viewport_height = min(canvas_size[1], self.root.winfo_height() - 150)
            self.canvas.config(width=max(viewport_width, 400), 
                              height=max(viewport_height, 400))
            self.draw_board([-1] * n)
            self.status.config(text=f"Board size changed to {n}x{n}. Ready to solve.")

    def draw_board(self, state: Optional[List[int]], action: Optional[str] = None, 
                   col: Optional[int] = None, row: Optional[int] = None) -> None:
        """
        Draw the chessboard with queens.
        
        Args:
            state: List where state[col] = row (queen positions), or None for empty board
            action: Visualization action ("place_temp", "place_confirm", "remove", or None)
            col: Column index for action (if applicable)
            row: Row index for action (if applicable)
        """
        n = self.n_var.get()
        cell = self.CELL_SIZE
        size = cell * n
        margin = 28
        
        # IMPROVED: Ensure canvas is properly sized and scrollable
        canvas_size = self._calculate_canvas_size(n)
        total_w, total_h = canvas_size  # Extract width and height for use in drawing
        
        # Update scroll region to match actual board size
        self.canvas.config(scrollregion=(0, 0, total_w, total_h))
        
        # Set viewport size (visible area) - allow overflow with scrolling
        viewport_width = min(total_w, self.root.winfo_width() - 50)
        viewport_height = min(total_h, self.root.winfo_height() - 150)
        self.canvas.config(width=max(viewport_width, 400), 
                          height=max(viewport_height, 400))
        
        self.canvas.delete("all")

        # colors
        light = "#e9e5dd"
        dark = "#070707"
        border_color = "#29211a"
        board_x0, board_y0 = margin, margin

        self.canvas.create_rectangle(0, 0, total_w, total_h, fill="#eeeae4", outline="")
        self.canvas.create_rectangle(board_x0-3, board_y0-3, board_x0 + size +3, board_y0 + size +3, fill=border_color, outline="")

        for r in range(n):
            for c in range(n):
                x0 = board_x0 + c*cell
                y0 = board_y0 + r*cell
                x1 = x0 + cell
                y1 = y0 + cell
                fill = light if (r + c) % 2 == 0 else dark
                self.canvas.create_rectangle(x0+2, y0+2, x1-2, y1-2, fill=fill, outline="#7a5a40")

        coord_font = ("Segoe UI", max(10, int(cell*0.18)))
        queen_font = ("Segoe UI Symbol", max(12, int(cell*0.6)))
        files = [chr(ord('a') + i) for i in range(n)]
        
        # Draw column labels (a-h) - top and bottom
        for c, f in enumerate(files):
            x = board_x0 + c*cell + cell/2
            # Top labels
            self.canvas.create_text(x, margin/2, text=f, font=coord_font, fill="#2c2c2c")
            # Bottom labels - FIXED: Better padding from bottom edge
            self.canvas.create_text(x, board_y0 + size + margin - margin/2, text=f, 
                                   font=coord_font, fill="#2c2c2c")
        
        # Draw row labels (1-8) - left and right
        for r in range(n):
            y = board_y0 + r*cell + cell/2
            rank_label = str(n - r)
            # Left labels
            self.canvas.create_text(margin/2, y, text=rank_label, font=coord_font, fill="#2c2c2c")
            # Right labels - FIXED: Better padding from right edge
            self.canvas.create_text(board_x0 + size + margin - margin/2, y, text=rank_label, 
                                  font=coord_font, fill="#2c2c2c")

        if state:
            # Check if all queens are placed and if it's a valid solution
            all_placed = all((v is not None and v != -1) for v in state)
            is_valid_solution = (all_placed and count_conflicts(state) == 0) if all_placed else False
            is_confirmed = (action == "place_confirm" or is_valid_solution)
            
            # Find conflicting queens (for visualization) - only if not confirmed solution
            conflicting_queens = set()
            if not is_confirmed and all_placed:
                for i in range(n):
                    if state[i] == -1 or state[i] is None:
                        continue
                    for j in range(i + 1, n):
                        if state[j] == -1 or state[j] is None:
                            continue
                        # Check if queens attack each other
                        if (state[i] == state[j] or  # Same row
                            abs(state[i] - state[j]) == abs(i - j)):  # Same diagonal
                            conflicting_queens.add(i)
                            conflicting_queens.add(j)
            
            for c_idx, r_idx in enumerate(state):
                if r_idx == -1 or r_idx is None:
                    continue
                x_center = board_x0 + c_idx*cell + cell/2
                y_center = board_y0 + r_idx*cell + cell/2
                x0 = board_x0 + c_idx*cell
                y0 = board_y0 + r_idx*cell
                x1 = x0 + cell
                y1 = y0 + cell

                # Confirmed final solution (green queens)
                if is_confirmed:
                    if self.queen_image:
                        self.canvas.create_image(x_center, y_center, image=self.queen_image)
                    else:
                        self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#0b4d0b")
                        self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill="#2fbf2f")
                # Show conflict (X mark) if queen is in conflict
                elif c_idx in conflicting_queens:
                    # Draw queen first
                    square_is_light = ((r_idx + c_idx) % 2 == 0)
                    fill_color = "#1b1b1b" if square_is_light else "#ffffff"
                    self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#333333")
                    self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill=fill_color)
                    # Draw X mark over conflicting queen
                    pad = 12
                    self.canvas.create_line(x0+pad, y0+pad, x1-pad, y1-pad, width=3, fill="#ff3333")
                    self.canvas.create_line(x0+pad, y1-pad, x1-pad, y0+pad, width=3, fill="#ff3333")
                else:
                    # Normal queen placement (no conflict)
                    square_is_light = ((r_idx + c_idx) % 2 == 0)
                    fill_color = "#1b1b1b" if square_is_light else "#ffffff"
                    self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#333333")
                    self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill=fill_color)

        # action overlays
        if action == "place_temp" and col is not None and row is not None:
            x0 = board_x0 + col*cell
            y0 = board_y0 + row*cell
            x1 = x0 + cell
            y1 = y0 + cell
            self.canvas.create_oval(x0+10, y0+10, x1-10, y1-10, fill="#7ee37e", outline="#3fa83f")
            x_center = (x0 + x1)/2
            y_center = (y0 + y1)/2
            self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#114d11")
            self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill="#1bb81b")
        if action == "remove" and col is not None and row is not None:
            x0 = board_x0 + col*cell
            y0 = board_y0 + row*cell
            x1 = x0 + cell
            y1 = y0 + cell
            pad = 12
            self.canvas.create_line(x0+pad, y0+pad, x1-pad, y1-pad, width=4, fill="#aa2222")
            self.canvas.create_line(x0+pad, y1-pad, x1-pad, y0+pad, width=4, fill="#aa2222")

        self.root.update_idletasks()

    def start(self) -> None:
        """Start solving with selected algorithm."""
        # IMPROVED: Prevent multiple simultaneous solves
        if self.is_solving:
            messagebox.showwarning("Already Running", 
                                 "An algorithm is already running. Please wait for it to finish.")
            return
        
        n = self.n_var.get()
        if n < self.MIN_N:
            messagebox.showwarning("Invalid N", f"N must be at least {self.MIN_N}.")
            return
        if n > self.MAX_N:
            messagebox.showwarning("Invalid N", 
                                 f"N is limited to {self.MAX_N} for performance.")
            return
        
        alg = self.alg_var.get()
        
        # Update UI state
        self.is_solving = True
        self.solve_button.config(state="disabled")
        self.status.config(text=f"Running {alg} algorithm (N={n})... Please wait.")
        
        # Run algorithm in separate thread to avoid freezing UI
        thread = threading.Thread(target=self._run_selected, args=(alg, n, self.FIXED_DELAY), daemon=True)
        thread.start()

    def _visual_callback(self, board_state: List[int], action: Optional[str] = None,
                        col: Optional[int] = None, row: Optional[int] = None) -> None:
        """
        Callback function for algorithms to update visualization.
        Schedules drawing on main thread to avoid threading issues.
        
        Args:
            board_state: Current board state
            action: Visualization action
            col: Column for action
            row: Row for action
        """
        def _do():
            self.draw_board(board_state, action=action, col=col, row=row)
        self.root.after(0, _do)

    def _run_selected(self, alg: str, n: int, delay: float) -> None:
        """
        Run the selected algorithm in a separate thread.
        
        Args:
            alg: Algorithm name
            n: Board size
            delay: Visualization delay (fixed)
        """
        try:
            result = None
            
            # Measure execution time
            start_time = time.time()
            
            if alg == "Backtracking":
                result = backtracking_solve(n, visualize_callback=self._visual_callback, delay=delay)
            elif alg == "Best-First":
                # IMPROVED: Use best_first_solve instead of greedy_solve
                result = best_first_solve(n, visualize_callback=self._visual_callback, delay=delay)
            elif alg == "Hill-Climb":
                result = hill_climb_solve(n, visualize_callback=self._visual_callback, delay=delay)
            elif alg == "Cultural":
                result = cultural_solve(n, visualize_callback=self._visual_callback, delay=delay)
            else:
                self.root.after(0, lambda: self.status.config(
                    text=f"Error: Unknown algorithm '{alg}'"))
                self.is_solving = False
                self.root.after(0, lambda: self.solve_button.config(state="normal"))
                return
            
            # Calculate elapsed time
            elapsed_time = time.time() - start_time
            
            # Update UI on main thread
            def update_ui():
                self.is_solving = False
                self.solve_button.config(state="normal")
                
                # Format time display
                if elapsed_time < 1:
                    time_str = f"{elapsed_time * 1000:.1f} ms"
                elif elapsed_time < 60:
                    time_str = f"{elapsed_time:.2f} s"
                else:
                    minutes = int(elapsed_time // 60)
                    seconds = elapsed_time % 60
                    time_str = f"{minutes}m {seconds:.1f}s"
                
                # Handle multiple solutions (for backtracking) or single solution
                if isinstance(result, list) and len(result) > 0:
                    # Check if result is a list of lists (multiple solutions) or single solution
                    if isinstance(result[0], list):
                        # Multiple solutions found (backtracking returns List[List[int]])
                        self.all_solutions = result
                        self.current_solution_idx = 0
                        num_solutions = len(result)
                        
                        # Show navigation controls
                        self.nav_frame.pack(padx=8, pady=4, fill="x", before=self.status)
                        self._update_navigation_buttons()
                        self._update_solution_label()  # Update label to show correct count
                        
                        # Display first solution
                        self.draw_board(result[0])
                        
                        # Format first solution for display
                        first_solution_str = str(result[0])
                        if len(first_solution_str) > 60:
                            first_solution_str = first_solution_str[:57] + "..."
                        
                        self.status.config(
                            text=f"✓ Found {num_solutions} solution(s) using {alg} (N={n}) in {time_str}. "
                                 f"Solution 1: {first_solution_str} - Use navigation buttons to view all solutions.")
                    else:
                        # Single solution found (other algorithms return List[int])
                        self.all_solutions = [result]
                        self.current_solution_idx = 0
                        self.nav_frame.pack_forget()  # Hide navigation for single solution
                        
                        # Display the solution
                        self.draw_board(result)
                        
                        # Format solution for display (limit length for large N)
                        solution_str = str(result)
                        if len(solution_str) > 60:
                            solution_str = solution_str[:57] + "..."
                        self.status.config(
                            text=f"✓ Solution found using {alg} (N={n}) in {time_str}: {solution_str}")
                else:
                    # No solution found
                    self.all_solutions = []
                    self.current_solution_idx = 0
                    self.nav_frame.pack_forget()
                    self.status.config(
                        text=f"✗ {alg} algorithm did not find a solution (N={n}) after {time_str}. "
                             "Try increasing max iterations or using a different algorithm.")
            
            self.root.after(0, update_ui)
            
        except Exception as e:
            # IMPROVED: Better error handling with detailed messages
            error_msg = f"Error running {alg} algorithm: {str(e)}"
            def show_error():
                messagebox.showerror("Algorithm Error", error_msg)
                self.is_solving = False
                self.solve_button.config(state="normal")
                self.status.config(text=f"Error: {error_msg}")
            self.root.after(0, show_error)
    
    def _prev_solution(self) -> None:
        """Navigate to previous solution."""
        if self.all_solutions and self.current_solution_idx > 0:
            self.current_solution_idx -= 1
            solution = self.all_solutions[self.current_solution_idx]
            self.draw_board(solution)
            self._update_navigation_buttons()
            self._update_solution_label()
            self._update_status_with_solution()
    
    def _next_solution(self) -> None:
        """Navigate to next solution."""
        if self.all_solutions and self.current_solution_idx < len(self.all_solutions) - 1:
            self.current_solution_idx += 1
            solution = self.all_solutions[self.current_solution_idx]
            self.draw_board(solution)
            self._update_navigation_buttons()
            self._update_solution_label()
            self._update_status_with_solution()
    
    def _update_status_with_solution(self) -> None:
        """Update status bar to show current solution position."""
        if self.all_solutions and len(self.all_solutions) > 1:
            solution = self.all_solutions[self.current_solution_idx]
            solution_str = str(solution)
            if len(solution_str) > 60:
                solution_str = solution_str[:57] + "..."
            num_solutions = len(self.all_solutions)
            self.status.config(
                text=f"✓ Solution {self.current_solution_idx + 1} of {num_solutions}: {solution_str}")
    
    def _update_navigation_buttons(self) -> None:
        """Update navigation button states based on current solution index."""
        num_solutions = len(self.all_solutions)
        if num_solutions <= 1:
            self.prev_button.config(state="disabled")
            self.next_button.config(state="disabled")
        else:
            self.prev_button.config(state="normal" if self.current_solution_idx > 0 else "disabled")
            self.next_button.config(state="normal" if self.current_solution_idx < num_solutions - 1 else "disabled")
    
    def _update_solution_label(self) -> None:
        """Update the solution counter label."""
        num_solutions = len(self.all_solutions)
        if num_solutions > 0:
            self.solution_label.config(
                text=f"Solution {self.current_solution_idx + 1} of {num_solutions}")
        else:
            self.solution_label.config(text="Solution 0 of 0")

    def clear_board(self) -> None:
        """Clear the board and reset to empty state."""
        if self.is_solving:
            messagebox.showinfo("Cannot Clear", 
                              "Cannot clear board while algorithm is running.")
            return
        
        n = self.n_var.get()
        self.all_solutions = []
        self.current_solution_idx = 0
        self.nav_frame.pack_forget()  # Hide navigation controls
        self.draw_board([-1] * n)
        self.status.config(text="Board cleared. Ready to solve.")

if __name__ == "__main__":
    root = tk.Tk()
    app = NQueensUI(root)
    root.mainloop()

