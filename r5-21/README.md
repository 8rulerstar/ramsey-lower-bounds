# A (5,21)-graph on 447 vertices: R(5,21) >= 448

`R5_21_447.txt` is a graph on 447 vertices built so that it has no K5 and no independent set of size 21, which gives

**R(5,21) >= 448.**

Earlier values: the dynamic survey *Small Ramsey Numbers* (S. P. Radziszowski, Electron. J. Combin. DS1, revision #18,
2026, https://doi.org/10.37236/21) lists R(5,21) >= 441 in Table IIa (from 2.3.i). This folder gave R(5,21) >= 445 on 2026-11-11 (`R5_21_444.txt`,
kept below as history). Peter J. Chrisbacher gave R(5,21) >= 447 on 2026-11-23 with a 446-vertex graph built the same
way with a 20-vertex common part, and pointed out that the full condition of the theorem allows larger common parts
than the triangle-free shorthand used here before
([Petebacher/ramsey-r5-20-21](https://github.com/Petebacher/ramsey-r5-20-21), graphs and text CC BY 4.0; no file of that
repository is used here). The new graph uses a 21-vertex common part.

## The theorem

X. Xu, Z. Shao and S. P. Radziszowski, *More constructive lower bounds on classical Ramsey numbers*, SIAM J. Discrete
Math. 25 (2011) 394-400, Theorem 3 (the general form of DS1 2.3.h): let k >= 4 and s, t >= 2, G a (k,s)-graph and H a (k,t)-graph,
and M a graph isomorphic to induced subgraphs of both. If V(M) splits into two nonempty parts W1, W2 such that for
i = 1, 2 and every vertex v of M outside W_i the graph M[W_i + v] has no K_{k-1}, then
R(k, s+t-1) >= n(G) + n(H) + n(M) + 1.

For k = 5 the condition says that every K4 of M has exactly two vertices in each part. Here k = 5, s = 17, t = 5:
384 + 42 + 21 + 1 = 448.

The glued graph F has vertex set V(G) + V(H) + W, where W holds a copy w_x of every vertex x of M. Edges: those of G and
of H; w_x w_y when x, y are adjacent in M and lie in the same part; w_x is joined to every neighbour in G of the G-copy
g(x) of x and to every neighbour in H of the H-copy h(x); and the matching g(x) h(x). `thm3_check.py` and `check447.py`
both build F this way from the inputs, and both rebuilds equal `R5_21_447.txt`. Vertex order in the file: G384 is
0-383, H42 is 384-425, and w_x is 426 + (position of x in `common_part_447.txt`).

## Ingredients

- G384: a (5,17)-graph on 384 vertices: one colour of the cubic-residue colouring of Mathon for p = 127 (R. Mathon,
  *Lower bounds for Ramsey numbers and association schemes*, J. Combin. Theory Ser. B 42 (1987) 122-127), restricted
  to 3p + 3 of the 3p + 6 vertices of the form of Xu and Radziszowski, *An improvement to Mathon's cyclotomic Ramsey
  colorings*, EJC 16 (2009) #N1. Vertices, in this order: u_i = (0, beta^i) for i = 0, 1, 2 (numbers 0-2), then
  (beta^i, a) for i = 0, 1, 2 and a = 0, ..., 126 (number 3 + 127 i + a), with beta = 3. Two vertices (x, y), (s, t) outside U x U are adjacent when x t - y s is a
  nonzero cube mod 127 or is 0; inside U only u0 u2 is an edge. `build.py` lines 13-24 is the exact rule. It is the
  same graph as for the 444-vertex graph. Xu, Shao and Radziszowski used a 387-vertex extension of it. Built as I
  read Fig. 1 of the 2009 paper, that extension has an independent 17-set in every colour, however the special edges
  are coloured (also reported in [chrispbsmolen/ramsey-witnesses](https://github.com/chrispbsmolen/ramsey-witnesses),
  `phase2/NOTES.md`), so the 384-vertex graph is used.
- H42: graph number 28 (0-based line index, not complemented) of B. D. McKay's list of 328 graphs on 42 vertices with
  no K5 and no independent 5-set ([r55_42some.g6](https://users.cecs.anu.edu.au/~bdm/data/ramsey.html), not included
  here; the copy used has sha256 067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb, 328 lines,
  downloaded in November 2026, and `reproduce.sh` checks it).
- M: 21 vertices (`common_part_447.txt`, one line with three fields: `h` lists the vertices of H42, `g` their images in G384
  in the same order, `side` the part, 0 = W1, 1 = W2). M has 94 edges and 18 copies of K4, each with two vertices in each part; W1 (11 vertices) has no
  triangle, W2 (10 vertices) has one, so the shorthand "both parts triangle-free" does not hold. Found by a
  branch-and-bound search for a common induced subgraph, run over 71 of the 656 graphs and complements of the list;
  larger common parts may exist.

## What is computed and what is proved (2026-12-03, Apple M4 Pro)

1. **No K5 in the 447-vertex graph**, by two programs: `vpar` over all 447 roots, and the bitset clique search of
   `check447.py` (it walks all 1,155,527 copies of K4 and finds no K5).
2. **Hypotheses**: G384 has no K5 and no independent 17-set (`vpar`, all roots, 3.5e8 nodes, 75 s); H42 has no K5
   and no independent 5-set (`verify` and `check447.py`); M is an induced subgraph of both; the condition
   on the parts holds. The last two are checked by two separately written programs, `thm3_check.py` (all 4-subsets
   of W_i + v, as the theorem states it) and `check447.py` (every K4 of M meets each part in two vertices).
3. **Not done: a direct check that the 447-vertex graph has no independent set of size 21.** This side follows from
   the theorem. It also follows from the short argument below, which uses only the construction, the induced copies of M
   and the two computed independence bounds, and not the condition on M (that condition is what keeps F free of K5, and that is
   checked directly in item 1). Chrisbacher checked the independent side of his 446-vertex graph directly by
   exhaustive search; that has not been done for this 447-vertex graph. A tabu search in review found independent
   sets of size 20 and none of size 21, which is consistent but proves nothing.
4. The checkers and scripts were written by me with the help of an AI coding assistant (Claude).

**Independent side.** Let I be an independent set of F. Put I_G = I ∩ V(G), I_H = I ∩ V(H), and
I_i = {x in W_i : w_x in I} for i = 1, 2. Let C1 be the x in I_1 with g(x) in I, and C2 the x in I_2 with h(x) in I.
Set A = I_G + g(I_1 - C1) + g(C2) in G and B = I_H + h(I_2 - C2) + h(C1) in H. The added vertices are new and
distinct: g(x) for x in I_1 - C1 is not in I by definition, g(x) for x in C2 is not in I because it is adjacent to
h(x), which is in I, and the two sets of added vertices come from different parts (the same for B). So
|A| + |B| = |I|. A is independent in G:

- I_G is independent.
- g(x) (x in I_1 - C1 or in C2) and y in I_G: w_x is not adjacent to y, so g(x) y is not an edge of G.
- g(x), g(y) with x, y both in I_1 - C1, or both in C2: w_x, w_y are not adjacent and lie in the same part, so x y
  is not an edge of M.
- g(x) with x in I_1 - C1 and g(y) with y in C2: if x y were an edge of M, then h(y) would be a neighbour of h(x) in
  H, so w_x would be adjacent to h(y), and both are in I.

The same argument with G and H exchanged shows that B is independent in H. So
|I| <= alpha(G384) + alpha(H42) <= 16 + 4 = 20. (The inequality alpha(F) <= alpha(G) + alpha(H) was also compared with
a brute force on 3000 random small instances with arbitrary common parts and splits; no counterexample, and the same
test finds violations at once when the edges from w_x to H are left out: `alpha_bruteforce.py` and
`alpha_bruteforce.py --control`.)

## Quick start

```sh
sh reproduce.sh      # put r55_42some.g6 next to it to also rebuild and check the ingredients (about 2 minutes)
```

## Files

| file | content |
|---|---|
| `R5_21_447.txt` | the 447-vertex graph: first line 447, then the adjacency matrix |
| `common_part_447.txt` | M: its vertices in H42, their images in G384, and the split |
| `R5_21_444.txt`, `common_part.txt` | the earlier 444-vertex graph and its common part (history, below) |
| `alpha_bruteforce.py` | brute-force test of alpha(F) <= alpha(G) + alpha(H) on small random instances |
| `thm3_check.py` | checker 1: the condition of Theorem 3, and a rebuild of the glued graph |
| `check447.py` | checker 2, written separately: induced copy, the K4 form of the condition, rebuild, no K5 in H42 and F, no independent 5-set in H42 |
| `build.py` | G384, and the 444-vertex graph below |
| `vpar.c`, `verify.c` | exhaustive clique and independent-set search |
| `reproduce.sh`, `SHA256SUMS` | all of the above in one run |

## History: R(5,21) >= 445 (2026-11-11)

`R5_21_444.txt`: the same G384, graph number 2 (0-based) of the same list as H, and an 18-vertex common part
(`common_part.txt`) split into two triangle-free parts of 9 vertices (the shorthand form of the condition), found by a
randomized local search. `build.py` rebuilds it and checks the induced copy and the triangle-free parts; `vpar` over
all 444 roots finds no K5; the independent side rests on the theorem (and on the argument above), as for the
447-vertex graph.
