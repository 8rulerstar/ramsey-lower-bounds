"""Brute-force test: alpha(F) <= alpha(G) + alpha(H) for the Theorem 3 construction (F as in README), with random
small G, H, any common induced M and any split. Usage: python3 alpha_bruteforce.py [--control]  (under a second)
--control leaves out the edges from w_x to H; the test must then report a violation (exit 1)."""
import random, itertools, sys
control = "--control" in sys.argv
def alpha(A):
    n = len(A); N = [sum(1 << j for j in range(n) if A[i][j]) for i in range(n)]; best = 0
    def rec(c, cand, s):
        nonlocal best
        if s + bin(cand).count("1") <= best: return
        if not cand: best = max(best, s); return
        v = cand.bit_length() - 1
        rec(c, cand & ~(1 << v) & ~N[v], s + 1); rec(c, cand & ~(1 << v), s)
    rec(0, (1 << n) - 1, 0); return best
def rg(n, p): 
    A = [[False]*n for _ in range(n)]
    for i, j in itertools.combinations(range(n), 2):
        if random.random() < p: A[i][j] = A[j][i] = True
    return A
random.seed(1); tested = 0; tight = 0
for trial in range(3000):
    nG = random.randint(4, 9); m = random.randint(1, nG)
    G = rg(nG, random.random()); g = random.sample(range(nG), m)
    nH = random.randint(m, 9); h = random.sample(range(nH), m)
    H = rg(nH, random.random())
    for a, b in itertools.combinations(range(m), 2): H[h[a]][h[b]] = H[h[b]][h[a]] = G[g[a]][g[b]]
    side = [random.randint(0, 1) for _ in range(m)]
    N = nG + nH + m; F = [[False]*N for _ in range(N)]
    def e(x, y): F[x][y] = F[y][x] = True
    for i, j in itertools.combinations(range(nG), 2):
        if G[i][j]: e(i, j)
    for i, j in itertools.combinations(range(nH), 2):
        if H[i][j]: e(nG+i, nG+j)
    for a in range(m):
        w = nG + nH + a; e(g[a], nG + h[a])
        for j in range(nG):
            if G[g[a]][j]: e(w, j)
        for j in range(nH):
            if H[h[a]][j] and not control: e(w, nG + j)
        for b in range(a):
            if side[a] == side[b] and G[g[a]][g[b]]: e(w, nG + nH + b)
    aF, aG, aH = alpha(F), alpha(G), alpha(H)
    if aF > aG + aH: print("violation at trial", trial, "alpha(F), alpha(G), alpha(H) =", aF, aG, aH); sys.exit(1)
    tested += 1; tight += aF == aG + aH
print("tested", tested, "all alpha(F) <= alpha(G)+alpha(H); equality in", tight)
