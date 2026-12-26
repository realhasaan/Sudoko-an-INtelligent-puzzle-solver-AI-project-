"""Five solvers behind one interface: solve(puzzle, algorithm) -> Result."""
import time
from collections import deque
from dataclasses import dataclass, field
from csp import PEERS, conflicts, domains

ALGORITHMS = {  # name: (forward checking, MRV+LCV, AC-3)
    "Backtracking": (False, False, False),
    "Forward checking": (True, False, False),
    "MRV + LCV": (True, True, False),
    "AC-3 (MAC)": (False, False, True),
    "Combined": (True, True, True),
}
TRACE_LIMIT = 20000

@dataclass
class Result:
    solution: list = None
    nodes: int = 0
    backtracks: int = 0
    ms: float = 0.0
    timed_out: bool = False
    trace: list = field(default_factory=list)  # (cell, digit); digit 0 = undone

def ac3(dom, arcs):
    queue = deque(arcs)
    while queue:
        xi, xj = queue.popleft()
        # For "not equal", a value loses support only if xj is fixed to it.
        if len(dom[xj]) == 1:
            value = next(iter(dom[xj]))
            if value in dom[xi]:
                dom[xi].discard(value)
                if not dom[xi]:
                    return False
                queue.extend((xk, xi) for xk in PEERS[xi] if xk != xj)
    return True

def solve(puzzle, algorithm, time_limit=30.0, record=False):
    fc, heuristics, arc = ALGORITHMS[algorithm]
    res = Result()
    if conflicts(puzzle):
        return res
    grid = puzzle[:]
    start = time.perf_counter()

    def log(cell, value):
        if record and len(res.trace) < TRACE_LIMIT:
            res.trace.append((cell, value))

    def search(dom):
        if time.perf_counter() - start > time_limit:
            raise TimeoutError
        empty = [i for i in range(81) if not grid[i]]
        if not empty:
            return True
        cell = min(empty, key=lambda i: len(dom[i])) if heuristics else empty[0]
        values = sorted(dom[cell])
        if heuristics:
            values.sort(key=lambda v: sum(v in dom[p] for p in PEERS[cell] if not grid[p]))
        for v in values:
            if not (fc or arc) and any(grid[p] == v for p in PEERS[cell]):
                continue
            res.nodes += 1
            grid[cell] = v
            log(cell, v)
            new, ok = dom, True
            if fc or arc:
                new = [d.copy() for d in dom]
                new[cell] = {v}
            if fc:
                for p in PEERS[cell]:
                    if not grid[p]:
                        new[p].discard(v)
                        ok = ok and bool(new[p])
            if ok and arc:
                ok = ac3(new, [(p, cell) for p in PEERS[cell]])
            if ok and search(new):
                return True
            grid[cell] = 0
            res.backtracks += 1
            log(cell, 0)
        return False

    try:
        dom = domains(puzzle)
        ok = True
        if fc:  # prune the givens from their peers
            for i, v in enumerate(puzzle):
                if v:
                    for p in PEERS[i]:
                        if not puzzle[p]:
                            dom[p].discard(v)
            ok = all(dom)
        if ok and arc:
            ok = ac3(dom, [(i, p) for i in range(81) for p in PEERS[i]])
        if ok and search(dom):
            res.solution = grid[:]
    except TimeoutError:
        res.timed_out = True
    res.ms = (time.perf_counter() - start) * 1000
    return res
