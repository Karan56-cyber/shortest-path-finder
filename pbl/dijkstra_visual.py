import tkinter as tk
from tkinter import messagebox
from math import inf

CELL_SIZE = 28
ROWS = 15
COLS = 25

COLOR_BG = "#0f172a"
COLOR_GRID_BG = "#0b1220"
COLOR_CELL = "#111827"
COLOR_BORDER = "#1f2937"
COLOR_WALL = "#334155"
COLOR_START = "#16a34a"
COLOR_END = "#ef4444"
COLOR_VISITED = "#0ea5e9"
COLOR_PATH = "#f59e0b"

class App:
	def __init__(self, root: tk.Tk) -> None:
		self.root = root
		self.root.title("Dijkstra Visualizer (Tkinter)")
		self.root.configure(bg=COLOR_BG)

		self.rows = ROWS
		self.cols = COLS
		self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
		self.start = (0, 0)
		self.end = (self.rows - 1, self.cols - 1)

		self.toolbar = tk.Frame(root, bg=COLOR_BG)
		self.toolbar.pack(side=tk.TOP, fill=tk.X, padx=10, pady=8)

		tk_label = lambda text: tk.Label(self.toolbar, text=text, fg="#e2e8f0", bg=COLOR_BG)
		tk_label("Rows").pack(side=tk.LEFT)
		self.rows_var = tk.IntVar(value=self.rows)
		self.rows_entry = tk.Entry(self.toolbar, textvariable=self.rows_var, width=4)
		self.rows_entry.pack(side=tk.LEFT, padx=6)

		tk_label("Cols").pack(side=tk.LEFT)
		self.cols_var = tk.IntVar(value=self.cols)
		self.cols_entry = tk.Entry(self.toolbar, textvariable=self.cols_var, width=4)
		self.cols_entry.pack(side=tk.LEFT, padx=6)

		self.build_btn = tk.Button(self.toolbar, text="Build Grid", command=self.build_grid)
		self.build_btn.pack(side=tk.LEFT, padx=6)
		self.clear_walls_btn = tk.Button(self.toolbar, text="Clear Walls", command=self.clear_walls)
		self.clear_walls_btn.pack(side=tk.LEFT, padx=6)
		self.clear_path_btn = tk.Button(self.toolbar, text="Clear Path", command=self.clear_path)
		self.clear_path_btn.pack(side=tk.LEFT, padx=6)
		self.run_btn = tk.Button(self.toolbar, text="Run Dijkstra", command=self.run_dijkstra)
		self.run_btn.pack(side=tk.LEFT, padx=6)

		self.hint = tk.Label(self.toolbar, text="Click = wall, Shift+Click = start, Alt+Click = end", fg="#94a3b8", bg=COLOR_BG)
		self.hint.pack(side=tk.LEFT, padx=10)

		self.canvas = tk.Canvas(root, width=self.cols*CELL_SIZE+2, height=self.rows*CELL_SIZE+2, bg=COLOR_GRID_BG, highlightthickness=0)
		self.canvas.pack(side=tk.TOP, padx=12, pady=12)
		self.canvas.bind("<Button-1>", self.on_click)
		self.canvas.bind_all("<KeyPress>", self.on_key)

		self.status = tk.Label(root, text="Ready.", fg="#cbd5e1", bg=COLOR_BG)
		self.status.pack(side=tk.BOTTOM, fill=tk.X, padx=12, pady=8)

		self.draw_grid()

	def set_status(self, text: str) -> None:
		self.status.config(text=text)

	def draw_grid(self) -> None:
		self.canvas.delete("all")
		self.canvas.config(width=self.cols*CELL_SIZE+2, height=self.rows*CELL_SIZE+2)
		for r in range(self.rows):
			for c in range(self.cols):
				x0 = c * CELL_SIZE + 1
				y0 = r * CELL_SIZE + 1
				x1 = x0 + CELL_SIZE - 2
				y1 = y0 + CELL_SIZE - 2
				fill = COLOR_CELL
				if (r, c) == self.start:
					fill = COLOR_START
				elif (r, c) == self.end:
					fill = COLOR_END
				elif self.grid[r][c] == 1:
					fill = COLOR_WALL
				self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=COLOR_BORDER, tags=f"cell-{r}-{c}")

	def update_cell(self, r: int, c: int, state: str) -> None:
		x0 = c * CELL_SIZE + 1
		y0 = r * CELL_SIZE + 1
		x1 = x0 + CELL_SIZE - 2
		y1 = y0 + CELL_SIZE - 2
		color = COLOR_CELL
		if state == "start": color = COLOR_START
		elif state == "end": color = COLOR_END
		elif state == "wall": color = COLOR_WALL
		elif state == "visited": color = COLOR_VISITED
		elif state == "path": color = COLOR_PATH
		self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline=COLOR_BORDER)
		self.canvas.update_idletasks()

	def on_click(self, event) -> None:
		c = event.x // CELL_SIZE
		r = event.y // CELL_SIZE
		if r < 0 or r >= self.rows or c < 0 or c >= self.cols:
			return
		# Shift: set start; Alt: set end; else toggle wall
		if event.state & 0x0001:  # Shift
			self.start = (r, c)
		elif event.state & 0x0008:  # Alt (may vary by platform)
			self.end = (r, c)
		else:
			if (r, c) == self.start or (r, c) == self.end:
				return
			self.grid[r][c] = 0 if self.grid[r][c] == 1 else 1
		self.clear_path()
		self.draw_grid()

	def on_key(self, event) -> None:
		# optional: shortcuts could be added
		pass

	def neighbors(self, r: int, c: int):
		for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
			r2, c2 = r+dr, c+dc
			if 0 <= r2 < self.rows and 0 <= c2 < self.cols:
				yield (r2, c2)

	def run_dijkstra(self) -> None:
		self.clear_path(keep_walls=True)
		sr, sc = self.start
		er, ec = self.end
		dist = [[inf for _ in range(self.cols)] for _ in range(self.rows)]
		vis = [[False for _ in range(self.cols)] for _ in range(self.rows)]
		parent = [[None for _ in range(self.cols)] for _ in range(self.rows)]
		dist[sr][sc] = 0

		def select_min():
			mr = mc = -1
			mv = inf
			for r in range(self.rows):
				for c in range(self.cols):
					if not vis[r][c] and dist[r][c] < mv:
						mv = dist[r][c]; mr = r; mc = c
			return mr, mc

		steps = 0
		while True:
			r, c = select_min()
			if r == -1: break
			if (r, c) == (er, ec): break
			vis[r][c] = True
			if (r, c) != (sr, sc):
				self.update_cell(r, c, "visited")
			for nr, nc in self.neighbors(r, c):
				if self.grid[nr][nc] == 1: continue
				if vis[nr][nc]: continue
				cand = dist[r][c] + 1
				if cand < dist[nr][nc]:
					dist[nr][nc] = cand
					parent[nr][nc] = (r, c)
			steps += 1
			if steps > self.rows * self.cols * 4:
				break

		if dist[er][ec] == inf:
			self.set_status("No path found.")
			return

		# reconstruct path
		pr, pc = er, ec
		path_len = 0
		while (pr, pc) != (sr, sc):
			if (pr, pc) != (er, ec):
				self.update_cell(pr, pc, "path")
			p = parent[pr][pc]
			if p is None:
				break
			pr, pc = p
			path_len += 1
		self.set_status(f"Path length: {path_len}")

	def clear_walls(self) -> None:
		for r in range(self.rows):
			for c in range(self.cols):
				if self.grid[r][c] == 1:
					self.grid[r][c] = 0
		self.draw_grid()
		self.set_status("Walls cleared.")

	def clear_path(self, keep_walls: bool=False) -> None:
		# redraw cells but keep walls/start/end
		for r in range(self.rows):
			for c in range(self.cols):
				if (r, c) == self.start:
					self.update_cell(r, c, "start")
				elif (r, c) == self.end:
					self.update_cell(r, c, "end")
				elif self.grid[r][c] == 1:
					self.update_cell(r, c, "wall")
				else:
					self.update_cell(r, c, "cell")

	def build_grid(self) -> None:
		try:
			rows = int(self.rows_var.get())
			cols = int(self.cols_var.get())
			if rows < 5 or rows > 50 or cols < 5 or cols > 50:
				raise ValueError
		except Exception:
			messagebox.showerror("Invalid size", "Rows/Cols must be between 5 and 50")
			return
		self.rows, self.cols = rows, cols
		self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
		self.start = (0, 0)
		self.end = (self.rows - 1, self.cols - 1)
		self.draw_grid()
		self.set_status("Grid built.")


def main() -> None:
	root = tk.Tk()
	App(root)
	root.mainloop()


if __name__ == "__main__":
	main()

