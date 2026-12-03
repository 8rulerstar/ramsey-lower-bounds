"""Checker 2 for the 447-vertex graph, written separately from thm3_check.py.
Usage: python3 check447.py G384.txt r55_42some.g6 28 common_part_447.txt R5_21_447.txt
Checks: M is induced in G384 and in H42 (line 28, 0-based, of McKay's r55_42some.g6, not complemented); every K4 of M
has exactly two vertices in each part (the condition of Theorem 3 for k = 5); a rebuild of F equals R5_21_447.txt;
H42 has no K5 and no independent 5-set; F has no K5 (exhaustive clique search on bitsets)."""
import sys, itertools
def need(ok, msg):  # explicit check, kept under python -O
    if not ok: print("FAIL:", msg); sys.exit(1)
def rd(p):
    t = open(p).read().split(); n = int(t[0]); rows = t[1:n+1]
    need(len(rows) == n and all(len(r) == n for r in rows), "bad input file")
    A = [[c == "1" for c in r] for r in rows]
    need(all(not A[i][i] for i in range(n)) and all(A[i][j] == A[j][i] for i in range(n) for j in range(n)), "bad input file")
    return A
def bits(A): return [sum(1 << j for j, x in enumerate(r) if x) for r in A]
def kfree(A, k):  # True iff no K_k (clique search over increasing indices)
    N = bits(A); n = len(A)
    def ext(cand, d):
        if d == k: return True
        while cand:
            v = cand.bit_length() - 1; cand &= ~(1 << v)
            if ext(cand & N[v], d + 1): return True
        return False
    return not ext((1 << n) - 1, 0)
def comp(A): return [[i != j and not A[i][j] for j in range(len(A))] for i in range(len(A))]
def rdg6(p, idx):
    s = [l.strip() for l in open(p) if l.strip()][idx]; n = ord(s[0]) - 63
    b = iter([(ord(c) - 63 >> (5 - i)) & 1 for c in s[1:] for i in range(6)])
    A = [[False] * n for _ in range(n)]
    for j in range(1, n):
        for i in range(j):
            if next(b): A[i][j] = A[j][i] = True
    return A
G, H, F = rd(sys.argv[1]), rdg6(sys.argv[2], int(sys.argv[3])), rd(sys.argv[5])
kv = dict(x.split("=") for x in open(sys.argv[4]).read().split())
h = [int(x) for x in kv["h"].split(",")]; g = [int(x) for x in kv["g"].split(",")]; side = [int(c) for c in kv["side"]]
m = len(h); nG, nH = len(G), len(H)
need(len(g) == m == len(side) and len(set(h)) == m and len(set(g)) == m, "spec shape")
need(all(H[h[a]][h[b]] == G[g[a]][g[b]] for a in range(m) for b in range(m)), "M not induced in both")
M = [[H[h[a]][h[b]] for b in range(m)] for a in range(m)]
need(0 < sum(side) < m, "empty part")
K4 = [q for q in itertools.combinations(range(m), 4) if all(M[a][b] for a, b in itertools.combinations(q, 2))]
bad = [q for q in K4 if sum(side[x] for x in q) != 2]
print(f"m={m} |W1|={m-sum(side)} |W2|={sum(side)} K4s in M={len(K4)} unbalanced={len(bad)}")
need(not bad, "full condition fails")
# rebuild F: order G(0..383), H(384..425), then M vertices in spec order (426..446)
N = nG + nH + m; R = [[False] * N for _ in range(N)]
def add(x, y): R[x][y] = R[y][x] = True
for i, j in itertools.combinations(range(nG), 2):
    if G[i][j]: add(i, j)
for i, j in itertools.combinations(range(nH), 2):
    if H[i][j]: add(nG + i, nG + j)
for a in range(m):
    w = nG + nH + a
    add(g[a], nG + h[a])                      # matching between the two copies of M
    for j in range(nG):
        if G[g[a]][j]: add(w, j)               # w_a sees the G-neighbours of its G copy
    for j in range(nH):
        if H[h[a]][j]: add(w, nG + j)          # and the H-neighbours of its H copy
    for b in range(a):
        if side[a] == side[b] and M[a][b]: add(w, nG + nH + b)
need(N == len(F) and R == F, "F differs from rebuild")
print("F rebuilt identically,", N, "vertices")
ok = kfree(H, 5) and kfree(comp(H), 5) and kfree(F, 5)
print("F has no K5" if ok else "FAIL"); sys.exit(0 if ok else 1)
