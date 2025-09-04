(function () {
	const gridEl = document.getElementById('grid');
	const rowsInput = document.getElementById('rows');
	const colsInput = document.getElementById('cols');
	const buildBtn = document.getElementById('buildGrid');
	const clearWallsBtn = document.getElementById('clearWalls');
	const clearPathBtn = document.getElementById('clearPath');
	const runBtn = document.getElementById('run');
	const statusEl = document.getElementById('status');

	let rows = parseInt(rowsInput.value, 10);
	let cols = parseInt(colsInput.value, 10);
	let grid = [];
	let start = { r: 0, c: 0 };
	let end = { r: rows - 1, c: cols - 1 };

	function setStatus(text) {
		statusEl.textContent = text;
	}

	function buildGrid() {
		rows = Math.max(5, Math.min(50, parseInt(rowsInput.value, 10) || 15));
		cols = Math.max(5, Math.min(50, parseInt(colsInput.value, 10) || 25));
		grid = new Array(rows).fill(null).map(() => new Array(cols).fill(0));
		start = { r: 0, c: 0 };
		end = { r: rows - 1, c: cols - 1 };
		renderGrid();
		setStatus('Grid built. Shift+Click = start, Alt+Click = end, Click = wall.');
	}

	function clearWalls() {
		for (let r = 0; r < rows; r++) {
			for (let c = 0; c < cols; c++) {
				if (grid[r][c] === 1) grid[r][c] = 0;
			}
		}
		renderGrid();
		setStatus('Walls cleared.');
	}

	function clearPathClasses() {
		Array.from(gridEl.children).forEach(cell => {
			cell.classList.remove('visited');
			cell.classList.remove('path');
		});
	}

	function clearPath() {
		clearPathClasses();
		setStatus('Cleared path highlights.');
	}

	function renderGrid() {
		gridEl.style.gridTemplateColumns = `repeat(${cols}, 24px)`;
		gridEl.innerHTML = '';
		for (let r = 0; r < rows; r++) {
			for (let c = 0; c < cols; c++) {
				const cell = document.createElement('div');
				cell.className = 'cell';
				cell.dataset.r = String(r);
				cell.dataset.c = String(c);
				updateCellClass(cell, r, c);
				cell.addEventListener('click', (e) => onCellClick(e, r, c));
				gridEl.appendChild(cell);
			}
		}
	}

	function updateCellClass(cell, r, c) {
		cell.classList.toggle('start', r === start.r && c === start.c);
		cell.classList.toggle('end', r === end.r && c === end.c);
		cell.classList.toggle('wall', grid[r][c] === 1);
	}

	function onCellClick(e, r, c) {
		clearPathClasses();
		if (e.shiftKey) {
			start = { r, c };
		} else if (e.altKey) {
			end = { r, c };
		} else {
			if (r === start.r && c === start.c) return;
			if (r === end.r && c === end.c) return;
			grid[r][c] = grid[r][c] === 1 ? 0 : 1;
		}
		const cell = e.currentTarget;
		updateCellClass(cell, r, c);
	}

	function neighbors(r, c) {
		const list = [];
		if (r > 0) list.push([r - 1, c]);
		if (r + 1 < rows) list.push([r + 1, c]);
		if (c > 0) list.push([r, c - 1]);
		if (c + 1 < cols) list.push([r, c + 1]);
		return list;
	}

	function runDijkstra() {
		clearPathClasses();
		const dist = Array.from({ length: rows }, () => new Array(cols).fill(Infinity));
		const visited = Array.from({ length: rows }, () => new Array(cols).fill(false));
		const parent = Array.from({ length: rows }, () => new Array(cols).fill(null));

		dist[start.r][start.c] = 0;

		function selectMin() {
			let mr = -1, mc = -1, mv = Infinity;
			for (let r = 0; r < rows; r++) {
				for (let c = 0; c < cols; c++) {
					if (!visited[r][c] && dist[r][c] < mv) {
						mv = dist[r][c]; mr = r; mc = c;
					}
				}
			}
			return [mr, mc];
		}

		let steps = 0;
		while (true) {
			const [r, c] = selectMin();
			if (r === -1) break;
			if (r === end.r && c === end.c) break;
			visited[r][c] = true;
			const idx = r * cols + c;
			const cellEl = gridEl.children[idx];
			if (cellEl && !cellEl.classList.contains('start') && !cellEl.classList.contains('end')) {
				cellEl.classList.add('visited');
			}
			for (const [nr, nc] of neighbors(r, c)) {
				if (grid[nr][nc] === 1) continue; // wall
				if (visited[nr][nc]) continue;
				const cand = dist[r][c] + 1;
				if (cand < dist[nr][nc]) {
					dist[nr][nc] = cand;
					parent[nr][nc] = [r, c];
				}
			}
			steps++;
			if (steps > rows * cols * 4) break; // safety
		}

		if (dist[end.r][end.c] === Infinity) {
			setStatus('No path found.');
			return;
		}

		// reconstruct path
		let pr = end.r, pc = end.c;
		const path = [];
		while (!(pr === start.r && pc === start.c)) {
			path.push([pr, pc]);
			const p = parent[pr][pc];
			if (!p) break;
			pr = p[0]; pc = p[1];
		}
		path.reverse();
		for (const [r, c] of path) {
			const idx = r * cols + c;
			const cellEl = gridEl.children[idx];
			if (cellEl && !cellEl.classList.contains('start') && !cellEl.classList.contains('end')) {
				cellEl.classList.add('path');
			}
		}
		setStatus(`Path length: ${dist[end.r][end.c]}`);
	}

	buildBtn.addEventListener('click', buildGrid);
	clearWallsBtn.addEventListener('click', clearWalls);
	clearPathBtn.addEventListener('click', clearPath);
	runBtn.addEventListener('click', runDijkstra);

	buildGrid();
})();
