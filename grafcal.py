import tkinter as tk
from tkinter import ttk, messagebox
import math

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np


SAFE_NAMES = {
    "sin": np.sin, "cos": np.cos, "tan": np.tan,
    "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
    "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
    "exp": np.exp, "log": np.log, "ln": np.log,
    "log10": np.log10, "log2": np.log2,
    "sqrt": np.sqrt, "abs": np.abs,
    "floor": np.floor, "ceil": np.ceil,
    "pi": np.pi, "e": np.e,
}

COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#ff7f0e",
          "#9467bd", "#8c564b", "#e377c2", "#17becf"]


class GraphCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Графический калькулятор")
        self.geometry("1100x700")

        self.rows = []      # список словарей: {frame, entry, color, var}
        self.row_count = 0

        # --- левая панель ---
        left = ttk.Frame(self, padding=8)
        left.pack(side="left", fill="y")

        ttk.Label(left, text="Функции y = f(x):",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w")

        self.rows_frame = ttk.Frame(left)
        self.rows_frame.pack(fill="x", pady=4)

        ttk.Button(left, text="+ Добавить функцию",
                   command=self.add_row).pack(fill="x", pady=6)

        ttk.Separator(left).pack(fill="x", pady=8)

        ttk.Label(left, text="Диапазон X:").pack(anchor="w")
        rng = ttk.Frame(left)
        rng.pack(fill="x")
        self.xmin_var = tk.StringVar(value="-10")
        self.xmax_var = tk.StringVar(value="10")
        ttk.Entry(rng, textvariable=self.xmin_var, width=7).pack(side="left")
        ttk.Label(rng, text=" .. ").pack(side="left")
        ttk.Entry(rng, textvariable=self.xmax_var, width=7).pack(side="left")

        ttk.Label(left, text="Диапазон Y:").pack(anchor="w", pady=(6, 0))
        rng2 = ttk.Frame(left)
        rng2.pack(fill="x")
        self.ymin_var = tk.StringVar(value="-10")
        self.ymax_var = tk.StringVar(value="10")
        ttk.Entry(rng2, textvariable=self.ymin_var, width=7).pack(side="left")
        ttk.Label(rng2, text=" .. ").pack(side="left")
        ttk.Entry(rng2, textvariable=self.ymax_var, width=7).pack(side="left")

        ttk.Button(left, text="Применить диапазон",
                   command=self.apply_range).pack(fill="x", pady=6)
        ttk.Button(left, text="Сброс вида",
                   command=self.reset_view).pack(fill="x")

        ttk.Separator(left).pack(fill="x", pady=8)
        self.coord_label = ttk.Label(left, text="x = ?, y = ?")
        self.coord_label.pack(anchor="w")

        ttk.Label(left,
                  text="Подсказки:\n"
                       "• колесо — зум\n"
                       "• функции: sin, cos, exp, log, sqrt…\n"
                       "• ^ или ** — степень\n"
                       "• Enter в поле — построить",
                  foreground="gray").pack(anchor="w", pady=(10, 0))

        # --- правая часть: график ---
        right = ttk.Frame(self)
        right.pack(side="right", fill="both", expand=True)

        self.fig = Figure(figsize=(7, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=right)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.canvas.mpl_connect("motion_notify_event", self.on_mouse_move)
        self.canvas.mpl_connect("scroll_event", self.on_scroll)

        # первая строка по умолчанию
        self.add_row("sin(x)")
        self.redraw()

    # ---------- работа со строками ----------
    def add_row(self, initial=""):
        color = COLORS[self.row_count % len(COLORS)]
        self.row_count += 1

        frame = ttk.Frame(self.rows_frame)
        frame.pack(fill="x", pady=2)

        swatch = tk.Label(frame, text="  ", bg=color)
        swatch.pack(side="left", padx=(0, 4))

        entry = ttk.Entry(frame, width=22)
        entry.insert(0, initial)
        entry.pack(side="left", fill="x", expand=True)
        entry.bind("<Return>", self.on_entry_change)
        entry.bind("<FocusOut>", self.on_entry_change)

        row = {"frame": frame, "entry": entry, "color": color}

        btn = ttk.Button(frame, text="✕", width=2,
                        command=lambda r=row: self.remove_row(r))
        btn.pack(side="left", padx=(4, 0))

        self.rows.append(row)
        self.redraw()

    def remove_row(self, row):
        row["frame"].destroy()
        self.rows.remove(row)
        self.redraw()

    def on_entry_change(self, event):
        self.redraw()

    # ---------- мышь ----------
    def on_mouse_move(self, event):
        if event.inaxes and event.xdata is not None:
            self.coord_label.config(
                text=f"x = {event.xdata:.4f}, y = {event.ydata:.4f}")

    def on_scroll(self, event):
        if not event.inaxes:
            return
        scale = 0.8 if event.button == "up" else 1.25
        xmin, xmax = self.ax.get_xlim()
        ymin, ymax = self.ax.get_ylim()
        cx, cy = event.xdata, event.ydata
        self.ax.set_xlim(cx + (xmin - cx) * scale, cx + (xmax - cx) * scale)
        self.ax.set_ylim(cy + (ymin - cy) * scale, cy + (ymax - cy) * scale)
        self.canvas.draw_idle()

    # ---------- диапазон ----------
    def apply_range(self):
        try:
            xmin = float(self.xmin_var.get())
            xmax = float(self.xmax_var.get())
            ymin = float(self.ymin_var.get())
            ymax = float(self.ymax_var.get())
            if xmin >= xmax or ymin >= ymax:
                raise ValueError("min должен быть меньше max")
        except ValueError as e:
            messagebox.showerror("Ошибка диапазона", str(e))
            return
        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        self.canvas.draw_idle()

    def reset_view(self):
        self.xmin_var.set("-10")
        self.xmax_var.set("10")
        self.ymin_var.set("-10")
        self.ymax_var.set("10")
        self.apply_range()

    # ---------- отрисовка ----------
    def redraw(self, *_):
        try:
            xmin = float(self.xmin_var.get())
            xmax = float(self.xmax_var.get())
        except ValueError:
            xmin, xmax = -10, 10

        self.ax.clear()
        self.ax.axhline(0, color="black", linewidth=0.7)
        self.ax.axvline(0, color="black", linewidth=0.7)
        self.ax.grid(True, linestyle="--", alpha=0.5)

        xs = np.linspace(xmin, xmax, 1000)

        for row in self.rows:
            expr = row["entry"].get().strip()
            if not expr:
                continue
            expr_py = expr.replace("^", "**")
            try:
                env = dict(SAFE_NAMES)
                env["x"] = xs
                with np.errstate(all="ignore"):
                    ys = eval(expr_py, {"__builtins__": {}}, env)
                ys = np.asarray(ys, dtype=float)
                self.ax.plot(xs, ys, color=row["color"], label=f"y = {expr}")
            except Exception as e:
                self.ax.plot([], [], label=f"[ошибка] {expr}: {e}")

        try:
            ymin = float(self.ymin_var.get())
            ymax = float(self.ymax_var.get())
            self.ax.set_xlim(xmin, xmax)
            self.ax.set_ylim(ymin, ymax)
        except ValueError:
            pass

        if self.rows:
            self.ax.legend(loc="upper right", fontsize=9)
        self.canvas.draw_idle()


if __name__ == "__main__":
    app = GraphCalculator()
    app.mainloop()
