"""Clique-side certificate for a glued graph F = F(Gamma, pos) that is too large for an all-roots clique search.
python3 -I clique_cert.py PUB spec.json F.txt [--flip u,v]
Three checks, none of which uses glue.build:
 (1) rule check on the file: for every pair of vertices u = (j,a), v = (l,b) of F (labelled in the order of the spec:
     Gamma-vertices in amalgam order, positions increasing), the file has an edge iff
        (j == l and rel(a,b) == 'P')  or  (j != l and j ~ l in Gamma and (a == b or rel(a,b) == 'Q')).
 (2) omega(Gamma) <= k - 1 by an all-roots search (build/vpar on the amalgam, written to a temporary file).
 (3) pattern bound: g(r) = max total size of r nonempty position sets K_1..K_r, each a P-clique of the pattern,
     pairwise compatible (every cross pair equal or Q). Brute force over the pattern.
Then every clique K of F has index set J a clique of Gamma (r = |J| <= k - 1), each K_j a P-clique, cross pairs equal or Q,
so |K| <= max_{r <= k-1} g(r).  Exit 0 iff (1), (2) hold and that maximum is <= k.
--flip u,v: negative control, flips that pair in memory before check (1)."""
import sys, os, json, subprocess, itertools, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glue
PUB, specfn, ffn = sys.argv[1:4]
flip = None
if '--flip' in sys.argv: flip = tuple(int(x) for x in sys.argv[sys.argv.index('--flip') + 1].split(','))
HERE = os.path.dirname(os.path.abspath(__file__))
base = os.path.dirname(os.path.abspath(specfn)); spec = json.load(open(specfn)); k = spec['k']
pat, C, t, design = glue.load_colouring(PUB, spec['colouring']); N, typ = glue.PATTERNS[pat]
parts = []
for p in spec['parts']:
    n_i, adj_i = glue.read_graph(os.path.join(base, p['graph'])); parts.append((n_i, adj_i, list(p['map'])))
m = len(parts[0][2])
Gam, owner, gid = glue.amalgam(parts, m)
pos = [list(range(N)) if o < 0 else sorted(design[o][0]) for o in owner]
n, F = glue.read_graph(ffn)
if flip:
    u, v = flip; F[u] ^= 1 << v; F[v] ^= 1 << u
# (1) rule check, written out pair by pair
V = [(j, c) for j in range(len(Gam)) for c in pos[j]]
ok1 = (len(V) == n); mism = 0
REL = [[typ(a, b) for b in range(N)] for a in range(N)]
if ok1:
    for u in range(n):
        j, a = V[u]; Fu = F[u]; Gj = Gam[j]; Ra = REL[a]
        if (Fu >> u) & 1: mism += 1
        for v in range(u + 1, n):
            l, b = V[v]
            if j == l: want = (Ra[b] == 'P')
            else: want = bool((Gj >> l) & 1) and (a == b or Ra[b] == 'Q')
            if want != bool((Fu >> v) & 1): mism += 1
    for u in range(n):          # symmetry of the file
        x = F[u]
        while x:
            v = (x & -x).bit_length() - 1; x &= x - 1
            if not (F[v] >> u) & 1: mism += 1
ok1 = ok1 and mism == 0
print(f"(1) rule check on {os.path.basename(ffn)}: {n} vertices, {n*(n-1)//2} pairs, mismatches {mism}: {'OK' if ok1 else 'FAIL'}")
# (2) omega(Gamma) <= k - 1
tmp = tempfile.mkdtemp(); gfn = os.path.join(tmp, 'gamma.txt'); glue.write_graph(gfn, len(Gam), Gam)
r = subprocess.run([os.path.join(HERE, 'build', 'vpar'), str(k), gfn, '0', '0', str(len(Gam))], capture_output=True, text=True)
line = (r.stdout.strip().splitlines() or ['?'])[-1]
ok2 = line.startswith('NONE')
print(f"(2) Gamma: {len(Gam)} vertices, common part {m}; search for K_{k}: {line}: {'OK' if ok2 else 'FAIL'}")
# (3) pattern bound
Pcl = []
for size in range(1, N + 1):
    found = False
    for S in itertools.combinations(range(N), size):
        if all(REL[a][b] == 'P' for a, b in itertools.combinations(S, 2)): Pcl.append(S); found = True
    if not found: break
def compat(S, T):
    return all(a == b or REL[a][b] == 'Q' for a in S for b in T)
selfc = [compat(S, S) for S in Pcl]          # only single positions are compatible with themselves
cm = [[compat(S, T) for T in Pcl] for S in Pcl]
g = {}
def dfs(start, chosen, total, r):
    if len(chosen) == r:
        if total > g.get(r, 0): g[r] = total
        return
    for i in range(start, len(Pcl)):
        if all(cm[i][c] for c in chosen) and (i not in chosen or selfc[i]):
            dfs(i if selfc[i] else i + 1, chosen + [i], total + len(Pcl[i]), r)
for r in range(1, k):
    dfs(0, [], 0, r)
bound = max(g.get(r, 0) for r in range(1, k))
print(f"(3) pattern {pat}: {len(Pcl)} P-cliques (largest {max(map(len, Pcl))}); g(r) for r = 1..{k-1}: {[g.get(r, 0) for r in range(1, k)]}; "
      f"max = {bound}")
ok = ok1 and ok2 and bound <= k
print(f"RESULT {'OK' if ok else 'FAIL'}: omega(F) <= {bound}" + (f", so F has no K_{k+1}" if ok else ''))
sys.exit(0 if ok else 1)
