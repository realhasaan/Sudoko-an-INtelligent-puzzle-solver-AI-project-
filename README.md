# Sudoku and Intelligent Puzzle Solver

A desktop AI project that models Sudoku as a Constraint Satisfaction Problem (CSP) and compares five solving strategies.

## Setup (Windows / VS Code)

Activate your project's virtual environment, then install the UI and chart libraries:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install PySide6 matplotlib pandas
```

## Run the application

```powershell
python main.py
```

## Features

- PySide6 desktop UI with light/dark themes and tabs.
- Editable 9×9 Sudoku board, with original clues and solver-filled values styled differently.
- Built-in Easy, Medium and Hard puzzles, plus loading an 81-cell `.txt` or `.csv` puzzle.
- Backtracking, Forward checking, MRV + LCV, AC-3 (MAC), and Combined solvers.
- Solve, Step, stop animation, reset, clear, and next-puzzle controls.
- Execution time, nodes expanded, backtracks, and conflict feedback.
- Benchmark table, execution-time chart, and CSV export.

## Notes

- The benchmark runs all configured puzzles for every algorithm and can take some time.
- A node is one tried assignment; a backtrack is one undone assignment.
- The solver's existing time limit is 30 seconds per puzzle run.
- To edit a puzzle, select a cell and type a digit 1–9; use Delete/Backspace to clear it.
# Sudoko-an-INtelligent-puzzle-solver-AI-project-
Presenting you my Artififcial INtelligence project which is basically a puzzle solver it uses multiple algorith to solve the sudoko puzzle game including (CSP,backtracking ,forward checking,mrv+lc and combined algorithm).
