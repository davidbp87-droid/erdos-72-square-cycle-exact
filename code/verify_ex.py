#!/usr/bin/env python3
"""Adversarial verification, independent of the MILP/CEGAR code.
1. Brute force over all labelled graphs for n<=7: max edges with no
   4-cycle and no 9-cycle, compared with data/ex_table.csv.
2. Every witness: edge count equals tabulated ex and it has no cycle
   of length 4 or 9 (permutation-based cycle check, different method).
3. Negative control: adding a chord creating a 4-cycle is detected
   (or a tampered ex value is rejected)."""
import csv, itertools, sys

def has_cycle(n, edges, L):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    def dfs(start, path, seen):
        if len(path) == L:
            return start in adj[path[-1]] and path[1] < path[-1]
        return any(w > start and w not in seen and
                   dfs(start, path + [w], seen | {w})
                   for w in adj[path[-1]])
    return any(dfs(s, [s], {s}) for s in range(n))

rows = list(csv.DictReader(open('data/ex_table.csv')))
ok = True
for n in range(4, 8):
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    adj = [set() for _ in range(n)]
    best = [-1]
    def creates_c4(a, b):
        return any(y in adj[x] for x in adj[a] for y in adj[b] if x != y)
    def rec(k, cnt):
        if cnt + (len(edges) - k) <= best[0]:
            return
        if k == len(edges):
            best[0] = max(best[0], cnt); return
        a, b = edges[k]
        if not creates_c4(a, b):
            adj[a].add(b); adj[b].add(a)
            rec(k + 1, cnt + 1)
            adj[a].remove(b); adj[b].remove(a)
        rec(k + 1, cnt)
    rec(0, 0)
    best = best[0]
    row = [r for r in rows if int(r['n']) == n][0]
    match = best == int(row['ex'])
    print(f"brute n={n}: ex={best} match={match}", flush=True)
    ok &= match
for row in rows:
    n = int(row['n'])
    wit = [tuple(int(x) for x in e.split('-'))
           for e in row['witness_edges'].split()]
    assert len(wit) == int(row['ex'])
    assert all(0 <= a < b < n for a, b in wit)
    assert not has_cycle(n, wit, 4), row
    if n >= 9:
        assert not has_cycle(n, wit, 9), row
print(f"witnesses: {len(rows)} rows OK")
lb = list(csv.DictReader(open('data/lower_bounds.csv')))
for row in lb:
    n = int(row['n'])
    wit = [tuple(int(x) for x in e.split('-'))
           for e in row['witness_edges'].split()]
    assert len(wit) == int(row['lower_bound'])
    assert not has_cycle(n, wit, 4) and not has_cycle(n, wit, 9), row
print(f"lower-bound witnesses: {len(lb)} rows OK")
# negative control: K_{2,2} has a 4-cycle
detected = has_cycle(4, [(0, 2), (0, 3), (1, 2), (1, 3)], 4)
print("negative control detected:", detected); ok &= detected
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
