"""Sudoku as a CSP: variables are cells 0..80, domains are sets, constraints are all-different."""

def _units():
    rows = [[r * 9 + c for c in range(9)] for r in range(9)]
    cols = [[r * 9 + c for r in range(9)] for c in range(9)]
    boxes = [[(br + r) * 9 + bc + c for r in range(3) for c in range(3)]
             for br in (0, 3, 6) for bc in (0, 3, 6)]
    return rows + cols + boxes

UNITS = _units()
PEERS = [sorted({p for u in UNITS if i in u for p in u} - {i}) for i in range(81)]

def parse(text):
    """Accept 81 cells; digits 1-9 are givens, 0 or . are blanks."""
    cells = [ch for ch in text if ch.isdigit() or ch == "."]
    if len(cells) != 81:
        raise ValueError(f"Expected 81 cells, found {len(cells)}.")
    return [0 if ch == "." else int(ch) for ch in cells]

def conflicts(grid):
    """Cells that break a row, column or box rule."""
    return {i for i in range(81) if grid[i] and any(grid[p] == grid[i] for p in PEERS[i])}

def domains(grid):
    return [{v} if v else set(range(1, 10)) for v in grid]
