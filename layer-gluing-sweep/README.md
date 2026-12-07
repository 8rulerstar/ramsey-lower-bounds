# Layer gluing with new common parts

The graphs in this directory give eight new lower bounds. Each is an instance of a gluing theorem whose proof is written in this repository (my own proofs, not yet refereed), applied to known Ramsey graphs and to a common induced subgraph found for it.

| Ramsey number | Bound | Previous | Witness order | Edges | Construction |
|---|---|---|---:|---:|---|
| R(7,23) | **≥ 1265** | 1253 (not in DS1 rev. 18; best value I could derive, by 2.3.i from R(4,22) ≥ 314) | 1264 | 227868 | twelve positions, two sides: G114c with P101c twice, m = 101 |
| R(7,24) | **≥ 1304** | 1277 ([jamesal1/ramsey_records](https://github.com/jamesal1/ramsey_records), 2026-12-06) | 1303 | 239690 | seven-position layer: G114c and P101c, m = 101 |
| R(8,15) | **≥ 877** | 873 (DS1 rev. 18) | 876 | 141272 | four-position layer: H204 and a 20-vertex part of H204 with no independent 3-set |
| R(8,16) | **≥ 914** | 891 ([jamesal1/ramsey_records](https://github.com/jamesal1/ramsey_records), 2026-12-06) | 913 | 151717 | four-position layer: H204 and a (7,4)-graph G35 sharing 31 vertices |
| R(8,23) | **≥ 1695** | 1677 (not in DS1 rev. 18; best value I could derive, by 2.3.i from R(7,12) ≥ 420 in [`r7-12`](../r7-12)) | 1694 | 441435 | seven-position layer: H204 and a (7,5)-graph G58 sharing 52 vertices |
| R(8,27) | **≥ 2505** | 2483 (not in DS1 rev. 18; best value I could derive, by 2.3.g/h from R(8,25) ≥ 2449 in [`twelve-copies`](../twelve-copies)) | 2504 | 904736 | twelve positions, two sides: G218c with H204c twice, m = 204 |
| R(8,28) | **≥ 2547** | 2514 (as for R(8,27)) | 2546 | 927219 | seven-position layer: G218c and H204c, m = 204 |
| R(10,16) | **≥ 1417** | 1337 ([jamesal1/ramsey_records](https://github.com/jamesal1/ramsey_records), 2026-12-06) | 1416 | 383005 | theorem D1: T564 and a (9,8)-graph G288 sharing 282 vertices |

Positions and vertices are numbered from 0.

## Theorems used

A (k,p)-graph has no k-clique and no independent p-set. In each case H (or G_1 in D1) is a (k,p)-graph, G (or G_2 in D1) a (k,q)-graph and, in the two-side case, G_1 and G_2 are (k,q_1)- and (k,q_2)-graphs; all of them contain the same induced subgraph M of order m, and k ≥ 4 (the seven-position layer also needs p, q ≥ 2, which holds in every case here).

| Construction | Bound | Proof and colour table |
|---|---|---|
| four-position layer | R(k+1, 2p+q−2) ≥ 4\|H\| + \|G\| + 2m + 1 | [`general-gluing`](../general-gluing), [`seven-position-gluing`](../seven-position-gluing) |
| seven-position layer | R(k+1, 3p+q−3) ≥ 7\|H\| + \|G\| + 4m + 1 | [`seven-position-gluing`](../seven-position-gluing) |
| twelve positions, two sides | R(k+1, 2p+q_1+q_2−3) ≥ 4\|H\| + \|G_1\| + \|G_2\| + 6m + 1 | [`general-gluing`](../general-gluing), colouring `Z12-T2SS` in `colourings.json` |
| theorem D1 | R(k+1, p+q−1) ≥ \|G_1\| + \|G_2\| + 2m + 1 | [`r8-12`](../r8-12) |

The two-side case is theorem DG of [`general-gluing`](../general-gluing) with the Z_12 pattern: H on positions 0, 1, 5, 6 (colours 0, 1), G_1 on position 2 (colour 2), G_2 on position 3 (colour 3). Its independent sets are bounded by 2(p−1) + (q_1−1) + (q_2−1), and its clique number by max(ω(Γ)+1, 4) as stated there.

## Inputs

- H204: the Taylor double cover of P(101), a (7,7)-graph (`inputs/H204.txt`, the same file as in [`general-gluing`](../general-gluing)); H204c is its complement.
- G114c: the 114-vertex (6,7)-graph of Exoo and Tatarevic, that is, the complement of `G114.txt` in [`general-gluing`](../general-gluing). Its first 101 vertices induce P101c, the complement of `P101.txt`.
- G218c: the complement of M. Tatarevic's 218-vertex (8,7)-graph (colour 1 of `graphs/g78.218` in [milostatarevic/ramsey-numbers](https://github.com/milostatarevic/ramsey-numbers)). It is not included, because the source repository has no license. `make_inputs.py` builds it from that file and checks its SHA-256. H204c sits in it by the first map of [`triple-gluing/maps_H204_in_G218.txt`](../triple-gluing/maps_H204_in_G218.txt).
- T564: the Taylor double cover of P(281), built by `make_inputs.py` with the rule that [`r7-12/build.py`](../r7-12/build.py) uses for H204. It is a (9,9)-graph: `make_candidate.py` searches all 564 roots for a 9-clique and an independent 9-set.

## New common parts

**Parts of H204 with small independence number.** A local search found induced subgraphs of H204 on 20, 31 and 52 vertices with independence number at most 2, 3 and 4. The vertex lists are the first maps in `inputs/spec_r8_15.json`, `spec_r8_16.json` and `spec_r8_23.json`. Searches for 21, 32 and 53 vertices found nothing, which proves nothing.

**Side graphs larger than the common part.** The side graph G need not equal M. Starting from M = M31 and M = M52, vertices were added one at a time, with a SAT solver choosing each new vertex's neighbourhood so that the graph stays a (7,4)- or (7,5)-graph. This gave G35 (`inputs/G35_74_extM31.txt`) and G58 (`inputs/G58_75_extM52.txt`), whose first 31 and 52 vertices are M. Each added vertex adds one to the bound.

**A cone in T564.** The 282 non-neighbours of vertex 0 of T564 induce a 140-regular graph L on 281 vertices together with one vertex adjacent to all of L. G288 is L together with an independent set of seven vertices, each adjacent to every vertex of L. The first of the seven plays the role of the cone vertex, so the first 282 vertices of G288 induce the same graph as those non-neighbours, so G288 and T564 share m = 282 vertices. G288 is a (9,8)-graph. A 9-clique would contain an 8-clique of L, and with the cone vertex it would give a 9-clique in T564. An independent set that contains one of the seven added vertices lies inside the seven, since each of them is adjacent to all of L, so it has at most 7 vertices. An independent 8-set would therefore lie inside L, and with vertex 0 it would give an independent 9-set in T564. This is the idea of G113cone in [`seven-position-gluing`](../seven-position-gluing), applied to T564.

## Checks

Run `sh check.sh` here (cc and Python 3.10 or later). Put `g78.218` in this folder to include R(8,27) and R(8,28). Without it, they are skipped, and the last line of the output says how many graphs were skipped. For every graph the script does the following.

1. **Independent side.** `make_candidate.py` rebuilds the graph from its specification in `inputs/`. It checks each input with `verify`, or with `vpar` over all roots when the input is too large for `verify` (T564). Then it checks, on the graph it built: every independent subset of one fibre is a label L with at least |L| colours; any two non-adjacent states of Γ-adjacent original vertices have disjoint colour sets; and the original vertices that can carry colour i form a set W_i inside one input graph. These checks bound the independence number by a short counting argument: in an independent set I, the original vertices whose label has colour i are pairwise non-adjacent in Γ (by the second check), so they form an independent set of an input graph (by the third); summing over the colours counts every vertex of I at least once (by the first). Nothing else of the written proof is used. The rebuilt file must equal the stored one byte for byte, and the bound it prints must equal the one written for that graph in `check.sh` (the same values as in the table).
2. **Clique side.** `clique_cert.py` checks that every pair of the stored graph follows the construction rule. It checks that Γ (the inputs with their common parts identified, before any copies are made) has no k-clique, by `vpar` over all roots, and that the pattern allows no larger clique.
3. **Second check with existing code.** For the four-position, two-side and D1 graphs, `pubcheck.py` rebuilds them with [`general-gluing/gluegen.py`](../general-gluing/gluegen.py) or [`r8-12/patglue.py`](../r8-12/patglue.py). It then runs `certifyDgen.py` or `certifyD1.py`. For the seven-position graphs, `l7s_check.py` imports the relation table, colour table check and clique search of [`seven-position-gluing/check.py`](../seven-position-gluing/check.py). It checks both inputs directly and compares every entry of the matrix with the construction.
4. With `--full`, a search for a (k+1)-clique over all roots of the whole graph (`vpar`, `vpar2560`).

The all-roots clique searches were run on my machine on all eight graphs, split into 48 parts each; the logs are not included, and steps 2 and 3 do not depend on them. None found a clique. Node counts:

| Graph | Clique size searched | Nodes |
|---|---:|---:|
| R7_23_1264 | 7 | 25,834,153 |
| R7_24_1303 | 7 | 41,307,904 |
| R8_15_876 | 8 | 76,513,828 |
| R8_16_913 | 8 | 95,553,917 |
| R8_23_1694 | 8 | 795,575,445 |
| R8_27_2504 | 8 | 1,981,572,982 |
| R8_28_2546 | 8 | 3,099,509,152 |
| R10_16_1416 | 10 | 5,035,499,911 |

| Uncompressed matrix | SHA-256 |
|---|---|
| R7_23_1264.txt | `d936954efe344ce87f8f3f6675f9ff3acb2f3f1d1acc9230d939c8c8642c3826` |
| R7_24_1303.txt | `71ad09aa5eadeaa42cb13f13d71cd5bf48e0fb3b5021762a33404c92b775d7b8` |
| R8_15_876.txt | `59fa4a67af859d89a7fb1816acd44b5c1aa961a3595cd6b529bac2dc0eca3867` |
| R8_16_913.txt | `20671765f7a89f46533fb248b6403701ddbb2068997af5c19ae8de0b5087c7ce` |
| R8_23_1694.txt | `4f43337ffd273a2a5655201cc12717bd2e3b45b129c52e1453233e84103d661b` |
| R8_27_2504.txt | `6b554546a88603aec7c3644d3ea90fe48e1ca5f9e6e98c5a5fa2fd6ab40598e9` |
| R8_28_2546.txt | `6d26925f1d2520325fdc1ba7f9383eb6ea4c3f4690fbb97aa2213c40f179c634` |
| R10_16_1416.txt | `6ace5b44720ec332afbf55509e984c6bc0a885eaac9714bafea7476c2643a5fa` |

The graph files are in `graphs/` (gzip; an order followed by one 0/1 row per vertex).
