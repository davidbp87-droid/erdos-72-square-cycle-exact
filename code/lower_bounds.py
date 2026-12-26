#!/usr/bin/env python3
"""Lower-bound witnesses for ex(n,{C4,C9}), n=10..14: deterministic
randomised greedy + local improvement (seed 72+n, 300 trials).
Optimality NOT claimed for these n."""
import csv, random

def has_bad(n, edges):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    for L in (4, 9):
        if L > n:
            continue
        found = []
        def dfs(s, path, seen):
            if len(path) == L:
                if s in adj[path[-1]] and path[1] < path[-1]:
                    found.append(tuple(path))
                return
            for w in adj[path[-1]]:
                if w > s and w not in seen:
                    seen.add(w); path.append(w); dfs(s, path, seen)
                    path.pop(); seen.remove(w)
        for s in range(n):
            dfs(s, [s], {s})
        if found:
            return True
    return False

rows = []
for n in range(10, 15):
    rng = random.Random(72 + n)
    all_e = [(i, j) for i in range(n) for j in range(i + 1, n)]
    best = []
    for _ in range(300):
        edges = []
        order = all_e[:]; rng.shuffle(order)
        for e in order:
            if not has_bad(n, edges + [e]):
                edges.append(e)
        improved = True
        while improved:
            improved = False
            for e in all_e:
                if e not in edges and not has_bad(n, edges + [e]):
                    edges.append(e); improved = True
        if len(edges) > len(best):
            best = edges[:]
    best = sorted(best)
    rows.append({'n': n, 'lower_bound': len(best),
                 'witness_edges': ' '.join(f"{a}-{b}" for a, b in best)})
    print(f"n={n} lower_bound={len(best)}", flush=True)
with open('data/lower_bounds.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['n', 'lower_bound', 'witness_edges'])
    w.writeheader(); w.writerows(rows)
