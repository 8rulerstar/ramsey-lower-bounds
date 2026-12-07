"""Position-pattern gluing (theorem DG of ramsey-lower-bounds), independent re-implementation.
Written 2026-12-07 for exp/20261207_gluesweep. Standard library only.

F(Gamma, pos): vertices (j, c), c in pos(j); (j,a) ~ (l,b) iff (j == l and rel(a,b) == 'P') or
(j ~ l in Gamma and (a == b or rel(a,b) == 'Q')).
Theorem DG: for a valid colouring C of the pattern, alpha(F) <= sum_i alpha(Gamma[W_i]),
W_i = {j : colour i in C(L) for some label L inside pos(j)}.
Graph file format: first line n, then n rows of 0/1."""
import itertools, json, os, sys, hashlib

def read_graph(fn):
    tok = open(fn).read().split()
    n = int(tok[0]); rows = tok[1:1 + n]
    assert len(rows) == n and all(len(r) == n and set(r) <= {'0', '1'} for r in rows), fn
    adj = [int(r[::-1], 2) for r in rows]          # bit b of adj[a] = adjacency a,b
    assert all(not (adj[i] >> i & 1) for i in range(n)), 'loop'
    assert all((adj[i] >> j & 1) == (adj[j] >> i & 1) for i in range(n) for j in range(i)), 'asymmetric'
    return n, adj

def rows_of(n, adj):
    return [format(adj[i], '0%db' % n)[::-1] for i in range(n)]

def write_graph(fn, n, adj):
    data = ('%d\n' % n + '\n'.join(rows_of(n, adj)) + '\n').encode()
    open(fn, 'wb').write(data)
    return hashlib.sha256(data).hexdigest()

def induced(adj, vs):
    """adjacency bitmasks of the subgraph induced on the list vs (in that order)."""
    idx = {v: i for i, v in enumerate(vs)}
    out = []
    for v in vs:
        r = 0; x = adj[v]
        for u in vs:
            if x >> u & 1: r |= 1 << idx[u]
        out.append(r)
    return out

def complement(n, adj):
    full = (1 << n) - 1
    return [full ^ adj[i] ^ (1 << i) for i in range(n)]

def paley(q):
    sq = {(x * x) % q for x in range(1, q)}
    return q, [sum(1 << j for j in range(q) if j != i and (i - j) % q in sq) for i in range(q)]

# ---- exact clique / independence (small graphs only; big ones go to build/verify, build/vpar)
def has_clique(adj, pool, size):
    if size == 0: return True
    if size == 1: return pool != 0
    while pool.bit_count() >= size:
        v = (pool & -pool).bit_length() - 1
        pool &= pool - 1
        if has_clique(adj, pool & adj[v], size - 1): return True
    return False

def omega(n, adj):
    k = 0
    while has_clique(adj, (1 << n) - 1, k + 1): k += 1
    return k

def alpha(n, adj):
    return omega(n, complement(n, adj))

# ---- patterns: typ(a, b) in {'same', 'P', 'Q', 'none'}
def typ7(a, b):
    d = (a - b) % 7
    return 'same' if d == 0 else ('P' if d in (1, 6) else 'Q')

def typ12grid(a, b):          # seven-position-gluing/README.md: P at circular distance 3 or 4, Q at 1, 2, 5, none at 6
    d = min((a - b) % 12, (b - a) % 12)
    return {0: 'same', 1: 'Q', 2: 'Q', 3: 'P', 4: 'P', 5: 'Q', 6: 'none'}[d]

def typ12d(a, b):             # twelve-copies pattern: P for differences 4, 6, 8; none for 3, 9; Q otherwise
    d = (a - b) % 12
    return {0: 'same', 4: 'P', 6: 'P', 8: 'P', 3: 'none', 9: 'none'}.get(d, 'Q')

def typD1(a, b):              # r8-12/README.md theorem D1: four positions, P for {0,1} and {2,3}, Q otherwise
    if a == b: return 'same'
    return 'P' if {a, b} in ({0, 1}, {2, 3}) else 'Q'

PATTERNS = {'Z7': (7, typ7), 'Z12grid': (12, typ12grid), 'Z12d': (12, typ12d), 'D1': (4, typD1)}

def labels_of(N, typ):
    return [L for k in range(1, N + 1) for L in itertools.combinations(range(N), k)
            if all(typ(a, b) != 'P' for a, b in itertools.combinations(L, 2))]

def separated(typ, L, M):
    return all(typ(a, b) in ('P', 'none') for a in L for b in M)

def check_colouring(N, typ, C, t):
    """C: dict label(tuple, sorted) -> frozenset of colours. Checks validity from the definition. Returns (#labels, #separated pairs)."""
    labs = labels_of(N, typ)
    assert set(labs) == set(C), 'label set differs from the stored colouring'
    for L in labs:
        assert C[L] <= frozenset(range(t)) and len(C[L]) >= len(L), ('colour count', L)
    ns = 0
    for L, M in itertools.combinations(labs, 2):
        if separated(typ, L, M):
            ns += 1
            assert not (C[L] & C[M]), ('separated labels share a colour', L, M)
    return len(labs), ns

def support(N, typ, C, t, S):
    """colours occurring on labels inside the position set S."""
    S = set(S); out = set()
    for L, cs in C.items():
        if set(L) <= S: out |= cs
    return out

def load_colouring(pub, name):
    """pub: path of ramsey-lower-bounds. name: 'Z7-T2S' (layer 0,1,3,4 colours 0,1; side 2 colour 2) or 'Z12grid-L7S'
    (layer 0..6 colours 0,1,2; side 7 colour 3) or a key of general-gluing/colourings.json.
    Returns (pattern name, C, t, design) with design = list of (positions, colours)."""
    if name == 'D1':   # G_1 on position 0 (colour 0), G_2 on position 1 (colour 1); positions 2, 3 carry copies of M
        C = {(0,): frozenset({0}), (1,): frozenset({1}), (2,): frozenset({0}), (3,): frozenset({1}),
             (0, 2): frozenset({0, 1}), (0, 3): frozenset({0, 1}), (1, 2): frozenset({0, 1}), (1, 3): frozenset({0, 1})}
        return 'D1', C, 2, [((0,), (0,)), ((1,), (1,))]
    if name == 'Z12grid-L7S':
        src = json.load(open(os.path.join(pub, 'seven-position-gluing', 'colouring12.json')))
        C = {tuple(int(x) for x in k.split(',')): frozenset(v) for k, v in src['label_colours'].items()}
        return 'Z12grid', C, 4, [(tuple(src['layer']), (0, 1, 2)), ((src['side'],), (3,))]
    allc = json.load(open(os.path.join(pub, 'general-gluing', 'colourings.json')))
    if name == 'Z7-T2S':
        name = 'Z7-T2S|(((0, 1, 3, 4), (0, 1)), ((2,), (2,)))'
    ent = allc[name]
    C = {tuple(int(x) for x in k.split(',')): frozenset(v) for k, v in ent['col'].items()}
    pat = 'Z7' if ent['N'] == 7 else 'Z12d'
    return pat, C, ent['t'], [(tuple(S), tuple(B)) for S, B in ent['design']]

def check_design(N, typ, C, t, design):
    """labels inside S_i use only colours B_i; the B_i are pairwise disjoint."""
    seen = set()
    for S, B in design:
        assert support(N, typ, C, t, S) <= set(B), ('layer uses a foreign colour', S, B)
        assert not (seen & set(B)); seen |= set(B)

def build(Gam, pos, typ):
    """Gam: adjacency bitmasks of Gamma; pos[j]: sorted list of positions. Returns (V, adj of F)."""
    V = [(j, c) for j in range(len(Gam)) for c in pos[j]]
    off = []; o = 0
    for j in range(len(Gam)):
        off.append(o); o += len(pos[j])
    n = len(V); adj = [0] * n
    N = 1 + max(c for _, c in V)
    T = [[typ(a, b) for b in range(N)] for a in range(N)]
    # for each position pair class, a mask builder over Gamma-vertices
    for a_idx, (j, c) in enumerate(V):
        r = 0; Gj = Gam[j]; Tc = T[c]
        for l in range(len(Gam)):
            base = off[l]
            if l == j:
                for i, d in enumerate(pos[l]):
                    if Tc[d] == 'P': r |= 1 << (base + i)
            elif Gj >> l & 1:
                for i, d in enumerate(pos[l]):
                    if Tc[d] in ('same', 'Q'): r |= 1 << (base + i)
        adj[a_idx] = r
    return V, adj

def amalgam(parts, m):
    """parts: list of (n_i, adj_i, map_i) with map_i a list of m vertices of part i (the copy of M, same order in every part).
    Returns (Gamma adjacency, owner list) with Gamma-vertices: M (0..m-1), then private vertices of part 0, part 1, ...
    owner[j] = -1 for M, else the part index."""
    M0 = induced(parts[0][1], parts[0][2])
    for n_i, adj_i, mp in parts:
        assert len(mp) == m and len(set(mp)) == m
        assert induced(adj_i, mp) == M0, 'M is not the same induced subgraph in every part'
    gid = []; owner = [-1] * m; cur = m
    for n_i, adj_i, mp in parts:
        d = {v: j for j, v in enumerate(mp)}
        for v in range(n_i):
            if v not in d:
                d[v] = cur; cur += 1; owner.append(len(gid))
        gid.append(d)
    Gam = [0] * cur
    for (n_i, adj_i, mp), d in zip(parts, gid):
        for a in range(n_i):
            x = adj_i[a]; ga = d[a]
            for b in range(n_i):
                if x >> b & 1: Gam[ga] |= 1 << d[b]
    return Gam, owner, gid

def w_sets(N, typ, C, t, pos):
    """W_i = {j : colour i occurs on a label inside pos[j]} (as sorted lists)."""
    cache = {}
    W = [[] for _ in range(t)]
    for j, p in enumerate(pos):
        key = tuple(p)
        if key not in cache: cache[key] = support(N, typ, C, t, p)
        for i in cache[key]: W[i].append(j)
    return W

def certificate(F, Gam, pos, typ, C, t):
    """Pair-condition certificate on the adjacency F itself (same idea as general-gluing/certifyDgen.py, written separately):
    1. every non-empty independent set of positions inside a fibre is a label;
    2. two fibre states with no F-edge between them and a common colour belong to Gamma-non-adjacent vertices.
    Returns (elements, admissible pairs, non-label independent sets, violations, W)."""
    n = len(Gam); off = [0] * (n + 1)
    for j in range(n): off[j + 1] = off[j] + len(pos[j])
    assert off[n] == len(F)
    states = []; bad = 0; W = [set() for _ in range(t)]
    for j in range(n):
        st = []
        for k in range(1, len(pos[j]) + 1):
            for idxs in itertools.combinations(range(len(pos[j])), k):
                vs = [off[j] + i for i in idxs]
                if any(F[a] >> b & 1 for a in vs for b in vs): continue
                L = tuple(pos[j][i] for i in idxs)
                if L not in C: bad += 1; continue
                vm = 0; nm = 0
                for a in vs: vm |= 1 << a; nm |= F[a]
                cm = 0
                for i in C[L]: cm |= 1 << i; W[i].add(j)
                st.append((vm, nm, cm))
        states.append(st)
    pairs = viol = 0
    for j in range(n):
        Gj = Gam[j]; sj = states[j]
        for l in range(j):
            adjG = Gj >> l & 1
            for vm, nm, cm in sj:
                for vm2, nm2, cm2 in states[l]:
                    if nm & vm2: continue
                    pairs += 1
                    if adjG and (cm & cm2): viol += 1
    return sum(map(len, states)), pairs, bad, viol, [sorted(w) for w in W]
