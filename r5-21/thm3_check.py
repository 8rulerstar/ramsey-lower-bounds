"""Checker 1 for the 447-vertex graph: XSR2 Theorem 3 (Xu, Shao, Radziszowski, SIAM J. DM 25 (2011), full condition) and builder of F.
Usage: python3 thm3_check.py k G.txt Hspec spec out_F.txt
  Hspec: path.txt (adjacency) or path.g6:IDX[:c] (0-based line, c = complement)
  spec: file with one line "h=..,.. g=..,.. side=0101.." (h_i in H maps to g_i in G; side 0 = W1, 1 = W2)
Checks (written from the theorem text, separately from the search code, which is not published):
  (a) h distinct, g distinct, H[h_i h_j] == G[g_i g_j] for all i < j (induced copy)
  (b) W1, W2 nonempty
  (c) for i in {1,2} and every v in V(M) - W_i: no K_{k-1} in M[W_i u {v}] (all (k-1)-subsets enumerated)
Then builds F on V(G) u V(H) u W1 u W2 (order: G, H, then M vertices in spec order):
  edges of G, of H, of M[W1], M[W2]; w_i u_j iff g_i g_j in E(G) (j != g_i); w_i v_j iff h_i h_j in E(H);
  matching u_{g_i} v_{h_i}; nothing between W1 and W2.
Exit 0 iff (a)-(c) hold."""
import sys, itertools
def readtxt(p):
    t = open(p).read().split(); n = int(t[0]); return [[c == "1" for c in r] for r in t[1:n + 1]]
def readg6(p, idx, comp):
    s = [l for l in open(p) if l.strip()][idx].strip(); n = ord(s[0]) - 63; bits = []
    for ch in s[1:]:
        v = ord(ch) - 63; bits += [(v >> k) & 1 for k in range(5, -1, -1)]
    A = [[False] * n for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j): A[i][j] = A[j][i] = bool(bits[k]); k += 1
    if comp: A = [[i != j and not A[i][j] for j in range(n)] for i in range(n)]
    return A
def loadH(spec):
    if ".g6:" in spec:
        parts = spec.split(":"); return readg6(parts[0], int(parts[1]), len(parts) > 2 and parts[2] == "c")
    return readtxt(spec)
k = int(sys.argv[1]); G = readtxt(sys.argv[2]); H = loadH(sys.argv[3])
f = dict(x.split("=") for x in open(sys.argv[4]).read().split())
hs = [int(x) for x in f["h"].split(",")]; gs = [int(x) for x in f["g"].split(",")]; sd = [int(c) for c in f["side"]]
m = len(hs)
if not len(gs) == m == len(sd): print("FAIL spec shape"); sys.exit(1)
ok = True
if len(set(hs)) != m or len(set(gs)) != m: print("FAIL (a) repeated vertex"); ok = False
bad = [(i, j) for i in range(m) for j in range(i + 1, m) if H[hs[i]][hs[j]] != G[gs[i]][gs[j]]]
if bad: print("FAIL (a) not induced, e.g.", bad[:3]); ok = False
W = [[i for i in range(m) if sd[i] == s] for s in (0, 1)]
if not W[0] or not W[1]: print("FAIL (b) empty part"); ok = False
adjM = lambda i, j: H[hs[i]][hs[j]]
viol = []
for s in (0, 1):
    for v in range(m):
        if sd[v] == s: continue
        S = W[s] + [v]
        for Q in itertools.combinations(S, k - 1):
            if all(adjM(a, b) for a, b in itertools.combinations(Q, 2)): viol.append((s + 1, v, Q))
if viol: print("FAIL (c)", len(viol), "violations, e.g.", viol[:2]); ok = False
nG, nH = len(G), len(H); N = nG + nH + m
F = [[False] * N for _ in range(N)]
def e(a, b): F[a][b] = F[b][a] = True
for i in range(nG):
    for j in range(i):
        if G[i][j]: e(i, j)
for i in range(nH):
    for j in range(i):
        if H[i][j]: e(nG + i, nG + j)
for i in range(m):
    wi = nG + nH + i
    for j in range(i):
        if sd[i] == sd[j] and adjM(i, j): e(wi, nG + nH + j)
    for j in range(nG):
        if j != gs[i] and G[gs[i]][j]: e(wi, j)
    for j in range(nH):
        if j != hs[i] and H[hs[i]][j]: e(wi, nG + j)
    e(gs[i], nG + hs[i])
open(sys.argv[5], "w").write(f"{N}\n" + "\n".join("".join("1" if x else "0" for x in r) for r in F) + "\n")
print(("OK" if ok else "FAIL"), f"k={k} n(G)={nG} n(H)={nH} m={m} |W1|={len(W[0])} |W2|={len(W[1])} -> F on {N} vertices,",
      f"bound R({k},s+t-1) >= {N + 1}" if ok else "no bound")
sys.exit(0 if ok else 1)
