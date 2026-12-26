#!/usr/bin/env python3
"""Exact ex(n,{C4,C9}) by MILP (HiGHS via scipy) with CEGAR cycle cuts.
Variables: edge indicators. Seed constraints: every 4-cycle misses an edge.
Iterate: solve max-edges MILP; enumerate 4- and 9-cycles in the witness;
add a cut per violated cycle; stop when none. Optimality of the final
MILP (a relaxation of the full problem) plus a feasible witness gives
exactness, modulo HiGHS branch-and-bound (solver-trusted, declared)."""
import csv, sys, time
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy import sparse
import numpy as np

def find_cycles(n, adj, L):
    out = []
    def dfs(start, path, seen):
        if len(path) == L:
            if start in adj[path[-1]] and path[1] < path[-1]:
                out.append(tuple(path))
            return
        for w in adj[path[-1]]:
            if w > start and w not in seen:
                seen.add(w); path.append(w); dfs(start, path, seen)
                path.pop(); seen.remove(w)
    for s in range(n):
        dfs(s, [s], {s})
    return out

def ex(n):
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    ei = {e: k for k, e in enumerate(edges)}
    complete = {i: set(j for j in range(n) if j != i) for i in range(n)}
    cons = [([ei[tuple(sorted((c[i], c[(i + 1) % 4])))] for i in range(4)], 3)
            for c in find_cycles(n, complete, 4)]
    for it in range(500):
        A = sparse.lil_matrix((len(cons), len(edges)))
        ub = np.empty(len(cons))
        for r, (es, u) in enumerate(cons):
            for e in es:
                A[r, e] = 1
            ub[r] = u
        t = time.time()
        res = milp(c=-np.ones(len(edges)), integrality=np.ones(len(edges)),
                   bounds=Bounds(0, 1),
                   constraints=LinearConstraint(A.tocsr(), -np.inf, ub),
                   options={'time_limit': 600})
        print(f"n={n} iter={it} cons={len(cons)} status={res.status} "
              f"obj={None if res.x is None else round(-res.fun,3)} "
              f"t={round(time.time()-t,1)}", flush=True)
        assert res.status == 0, res.message
        chosen = [edges[i] for i, v in enumerate(res.x) if v > 0.5]
        adj = {i: set() for i in range(n)}
        for a, b in chosen:
            adj[a].add(b); adj[b].add(a)
        bad = []
        for L in (4, 9):
            if L <= n:
                bad += find_cycles(n, adj, L)
        print(f"  edges={len(chosen)} bad_cycles={len(bad)}", flush=True)
        if not bad:
            return len(chosen), chosen
        for c in bad:
            L = len(c)
            cons.append(([ei[tuple(sorted((c[i], c[(i + 1) % L])))]
                          for i in range(L)], L - 1))
    raise RuntimeError("CEGAR did not converge")

if __name__ == '__main__':
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    rows = []
    for n in range(4, nmax + 1):
        e, wit = ex(n)
        rows.append({'n': n, 'ex': e,
                     'witness_edges': ' '.join(f"{a}-{b}" for a, b in wit)})
        print(f"EXACT n={n} ex={e}", flush=True)
    with open('data/ex_table.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['n', 'ex', 'witness_edges'])
        w.writeheader(); w.writerows(rows)
