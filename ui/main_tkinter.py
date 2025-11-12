# ui/main_tkinter.py (with green translucent place -> confirmed green queen)
import tkinter as tk
from tkinter import ttk, messagebox, PhotoImage
import threading
from algorithms.backtracking import solve_n_queens
import os

class NQueensUI:
    CELL = 64

    def __init__(self, root):
        self.root = root
        root.title("N-Queens Solver (Backtracking) ")

        self.n_var = tk.IntVar(value=8)
        self.speed_var = tk.DoubleVar(value=0.02)

        # Try load external queen image if available
        self.queen_image = None
        img_path = os.path.join(os.path.dirname(__file__), "..", "assets", "queen.png")
        img_path = os.path.normpath(img_path)
        if os.path.exists(img_path):
            try:
                self.queen_image = PhotoImage(file=img_path)
            except Exception:
                self.queen_image = None

        control = ttk.Frame(root)
        control.pack(padx=8, pady=6, anchor="w")

        ttk.Label(control, text="Board Size (N):").pack(side="left")
        ttk.Spinbox(control, from_=4, to=20, textvariable=self.n_var, width=5).pack(side="left", padx=4)

        ttk.Label(control, text="Speed (s):").pack(side="left", padx=(8,0))
        ttk.Scale(control, variable=self.speed_var, from_=0.0, to=0.4, orient="horizontal", length=150).pack(side="left", padx=4)

        ttk.Button(control, text="Solve", command=self.start).pack(side="left", padx=6)
        ttk.Button(control, text="Clear", command=self.clear_board).pack(side="left")

        self.canvas = tk.Canvas(root, width=8*self.CELL, height=8*self.CELL, bg="#f3f3f3", highlightthickness=0)
        self.canvas.pack(padx=8, pady=8)

        self.status = ttk.Label(root, text="Ready")
        self.status.pack(fill="x")

    def draw_board(self, state, action=None, col=None, row=None):
        """
        state: list length N where state[col] = row (or -1)
        action: "place_temp", "place_confirm", "remove", or None
        """
        n = self.n_var.get()
        cell = self.CELL
        size = cell * n
        margin = 28
        total_w = size + margin*2
        total_h = size + margin*2
        self.canvas.config(width=total_w, height=total_h)
        self.canvas.delete("all")

        # colors
        light = "#f3e6cf"
        dark = "#b07a4b"
        border_color = "#3b3026"

        board_x0, board_y0 = margin, margin
        board_x1, board_y1 = margin + size, margin + size

        # background and border
        self.canvas.create_rectangle(0, 0, total_w, total_h, fill="#eeeae4", outline="")
        self.canvas.create_rectangle(board_x0-3, board_y0-3, board_x1+3, board_y1+3, fill=border_color, outline="")

        # squares
        for r in range(n):
            for c in range(n):
                x0 = board_x0 + c*cell
                y0 = board_y0 + r*cell
                x1 = x0 + cell
                y1 = y0 + cell
                fill = light if (r + c) % 2 == 0 else dark
                self.canvas.create_rectangle(x0+2, y0+2, x1-2, y1-2, fill=fill, outline="#7a5a40")

        # coords
        coord_font = ("Segoe UI", max(10, int(cell*0.18)))
        queen_font = ("Segoe UI Symbol", max(12, int(cell*0.6)))
        files = [chr(ord('a') + i) for i in range(n)]
        for c, f in enumerate(files):
            x = board_x0 + c*cell + cell/2
            self.canvas.create_text(x, margin/2, text=f, font=coord_font, fill="#2c2c2c")
            self.canvas.create_text(x, margin/2 + size + margin - 10, text=f, font=coord_font, fill="#2c2c2c")
        for r in range(n):
            y = board_y0 + r*cell + cell/2
            rank_label = str(n - r)
            self.canvas.create_text(margin/2, y, text=rank_label, font=coord_font, fill="#2c2c2c")
            self.canvas.create_text(margin/2 + size + margin - 10, y, text=rank_label, font=coord_font, fill="#2c2c2c")

        # draw queens (default style: black/white symbol)
        if state:
            for c_idx, r_idx in enumerate(state):
                if r_idx == -1 or r_idx is None:
                    continue
                x_center = board_x0 + c_idx*cell + cell/2
                y_center = board_y0 + r_idx*cell + cell/2

                # If action is "place_confirm" and matches this col,row -> draw green queen
                if action == "place_confirm" and c_idx == col and r_idx == row:
                    if self.queen_image:
                        self.canvas.create_image(x_center, y_center, image=self.queen_image)
                    else:
                        # green queen for confirmed
                        self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#0b4d0b")
                        self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill="#2fbf2f")
                else:
                    # For final full solution (no -1 values) show confirmed queens green
                    if all((v is not None and v != -1) for v in state):
                        # treat as confirmed (final)
                        if self.queen_image:
                            self.canvas.create_image(x_center, y_center, image=self.queen_image)
                        else:
                            self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#0b4d0b")
                            self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill="#2fbf2f")
                    else:
                        # normal provisional queen (dark/light based on square)
                        square_is_light = ((r_idx + c_idx) % 2 == 0)
                        fill_color = "#1b1b1b" if square_is_light else "#ffffff"
                        self.canvas.create_text(x_center+1, y_center+1, text="♛", font=queen_font, fill="#333333")
                        self.canvas.create_text(x_center, y_center, text="♛", font=queen_font, fill=fill_color)

        # draw temporary highlight for actions (on top)
        if action == "place_temp" and col is not None and row is not None:
            x0 = board_x0 + col*cell
            y0 = board_y0 + row*cell
            x1 = x0 + cell
            y1 = y0 + cell
            # translucent green overlay (oval)
            # create a semi-transparent look by drawing two ovals (darker + lighter shadow)
            self.canvas.create_oval(x0+10, y0+10, x1-10, y1-10, fill="#7ee37e", outline="#3fa83f")
            # subtle symbol on top in darker green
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

    def start(self):
        n = self.n_var.get()
        if n < 4:
            messagebox.showwarning("Invalid N", "N must be at least 4.")
            return
        speed = float(self.speed_var.get())
        self.status.config(text=f"Solving N={n} ...")
        t = threading.Thread(target=self._run_solve, args=(n, speed), daemon=True)
        t.start()

    def _visualize_callback(self, board_state, action=None, col=None, row=None):
        def _do():
            self.draw_board(board_state, action=action, col=col, row=row)
        try:
            self.root.after(0, _do)
        except Exception:
            _do()

    def _run_solve(self, n, speed):
        try:
            result = solve_n_queens(n, visualize_callback=self._visualize_callback, delay=speed)
            if result:
                self.draw_board(result, action=None)
                self.status.config(text=f"Solved! {result}")
            else:
                self.status.config(text="No solution found.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status.config(text="Error")

    def clear_board(self):
        self.canvas.delete("all")
        self.status.config(text="Cleared")

if __name__ == "__main__":
    root = tk.Tk()
    app = NQueensUI(root)
    root.mainloop()
