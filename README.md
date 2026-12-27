# Erdős problem #72 — exact ex(n,{C4,C9}) for n<=9, lower bounds to 14 (square cycle lengths)

**Finite partial result only.** This package does not solve Erdős problem
#72 (already solved, below), claims no average-degree threshold, and is
not prize-eligible. It tabulates exact finite extremal edge counts for
the squares variant Erdős raised.

## Problem and prior work (declared)

#72 asks for a density-zero set A of cycle lengths and a constant c such
that every sufficiently large graph of average degree at least c contains
a cycle of length in A. Verstraëte (2005) proved such an A exists;
Liu–Montgomery (2020) proved it for A = powers of 2. Erdős had no guess
for A = squares; this package studies that variant finitely: graphs with
no cycle of square length (4, 9, 16, ...; 16 is beyond the range here).
The C4-only extremal numbers are classical (Kővári–Sós–Turán, Reiman);
the point here is the joint {C4,C9} restriction. No Erdős Problem a Day
submission and no Zenodo/DataCite December 2026 exact finite table for
#72 was located in searches on 2026-12-26 (OEIS: no matching sequence
located by description, hence no b-file/Links match; a negative search,
not a priority proof). December 2026 work on the related powers-of-two
problem #64 is declared as neighbouring, not used.

## Result

ex(n,{C4,C9}) = maximum edges in an n-vertex graph with no 4-cycle and
no 9-cycle. Exact values (`data/ex_table.csv`, with witnesses):

- n = 4..9: ex = 4, 6, 7, 9, 11, 13.

Lower bounds only (`data/lower_bounds.csv`, heuristic witnesses,
optimality NOT claimed): ex(10)>=15, ex(11)>=16, ex(12)>=18,
ex(13)>=19, ex(14)>=21. Exact ex(10) was not closed within the pilot
budget (MILP relaxation optimum 16 with 9-cycles present; best witness
15), so 15 <= ex(10) <= 16 is all that is claimed there.

## Method

MILP (HiGHS via scipy.optimize.milp, nice -n 10; `code/compute_ex.py`,
log `logs/compute_ex.log`): edge variables, seed cuts forbidding every
4-cycle, CEGAR cuts for 9-cycles found in optima. Optimality rests on
HiGHS branch-and-bound (solver-trusted, declared). Lower bounds:
deterministic randomised greedy + local improvement
(`code/lower_bounds.py`, seed 72+n).

## Verification (adversarial)

`code/verify_ex.py` (log `logs/verify_ex.log`, PASS):
1. Independent backtracking brute force reproduces ex(n) for n <= 7.
2. Every exact and lower-bound witness has the tabulated edge count and
   no 4- or 9-cycle (DFS cycle check).
3. Negative control (K_{2,2} has a 4-cycle) is detected.

## Reproduce

    ./run.sh

Requires python3 with scipy/numpy. Recomputes exact table, lower
bounds, and verifies.

## Reviewer note (Erdős Problem a Day review, 2026-12-27, submission h121kx: VERIFIED)

The reviewer reports that exhaustive enumeration settles the entries
left open above: ex(n,{C4,C9}) = 15, 16, 18, 20, 21, 23 for
n = 10..15 (in particular raising our n = 13 lower bound from 19 to
20), and that for n ≤ 9 the numbers coincide with the classical
C4-free values, OEIS A006855. Those n ≥ 10 exact values are the
reviewer's (2026-12-27), cited here and not claimed as computed in
this package, whose own exact claim remains n ≤ 9 with the lower
bounds tabulated above. Still finite/partial, no prize.
