"""Run every solver on every puzzle; averages per difficulty level."""
import csv
from csp import parse
from puzzles import PUZZLES
from solvers import ALGORITHMS, solve

COLUMNS = ["Level", "Algorithm", "Time (ms)", "Nodes", "Backtracks", "Solved"]

def run(progress=lambda text: None):
    rows = []
    for level, items in PUZZLES.items():
        for name in ALGORITHMS:
            progress(f"{level}: {name}")
            results = [solve(parse(p), name) for p in items]
            n = len(results)
            rows.append([level, name,
                         round(sum(r.ms for r in results) / n, 2),
                         round(sum(r.nodes for r in results) / n),
                         round(sum(r.backtracks for r in results) / n),
                         f"{sum(r.solution is not None for r in results)}/{n}"])
    return rows

def save_csv(rows, path):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows([COLUMNS] + rows)

if __name__ == "__main__":
    data = run(print)
    save_csv(data, "results.csv")
    for row in [COLUMNS] + data:
        print("{:8}{:18}{:>12}{:>9}{:>12}{:>8}".format(*map(str, row)))
