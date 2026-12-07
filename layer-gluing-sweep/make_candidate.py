"""Build one glued graph from a spec and certify its independent side.
python3 -I make_candidate.py PUB spec.json out.txt
spec.json: {"colouring": "Z7-T2S" | "Z12grid-L7S" | key of general-gluing/colourings.json,
            "k": k, "parts": [{"graph": file, "map": [m vertices], "s": s}, ...]}   (paths relative to the spec file)
parts[i] sits on the i-th position set of the colouring's design; part i must be a (k, s_i)-graph (checked with build/verify).
Output: the graph file, and on stdout the certificate summary. Exit 0 iff every check passed (the clique side is NOT
checked here: see clique_cert.py, or search all roots with build/vpar or vpar2560)."""
import sys, os, json, subprocess, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glue
PUB, specfn, outfn = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); VERIFY = os.path.join(HERE, 'build', 'verify'); VPAR = os.path.join(HERE, 'build', 'vpar')
base = os.path.dirname(os.path.abspath(specfn)); spec = json.load(open(specfn))
k = spec['k']
pat, C, t, design = glue.load_colouring(PUB, spec['colouring'])
N, typ = glue.PATTERNS[pat]
nl, ns = glue.check_colouring(N, typ, C, t); glue.check_design(N, typ, C, t, design)
print(f"colouring {spec['colouring']}: pattern {pat}, {nl} labels, {ns} separated pairs, design {design}: valid")
assert len(spec['parts']) == len(design)
parts = []; ok = True
for p in spec['parts']:
    fn = os.path.join(base, p['graph']); n_i, adj_i = glue.read_graph(fn)
    if p.get('skip_verify'):   # part too large for build/verify (MAXN 512): all-roots search with build/vpar, both sides
        for mode, size in ((0, k), (1, p['s'])):
            r = subprocess.run([VPAR, str(size), fn, str(mode), '0', str(n_i)], capture_output=True, text=True)
            line = (r.stdout.strip().splitlines() or ['?'])[-1]
            print(f"part {p['graph']}: n = {n_i}, vpar {size} mode {mode} (all roots): {line}")
            ok &= (r.returncode == 0 and line.startswith('NONE'))
    else:
        r = subprocess.run([VERIFY, str(k), str(p['s']), fn], capture_output=True, text=True)
        line = (r.stdout.strip().splitlines() or ['?'])[-1]
        print(f"part {p['graph']}: n = {n_i}, verify {k} {p['s']}: {line}")
        ok &= (r.returncode == 0)
    parts.append((n_i, adj_i, list(p['map'])))
m = len(parts[0][2])
Gam, owner, gid = glue.amalgam(parts, m)
pos = [list(range(N)) if o < 0 else sorted(design[o][0]) for o in owner]
V, F = glue.build(Gam, pos, typ)
sha = glue.write_graph(outfn, len(F), F)
nel, pairs, bad, viol, W = glue.certificate(F, Gam, pos, typ, C, t)
W2 = glue.w_sets(N, typ, C, t, pos)
assert W == W2, 'W from the file differs from W from the layout'
print(f"built {outfn}: {len(F)} vertices, {sum(x.bit_count() for x in F)//2} edges, sha256 {sha}")
print(f"certificate: Gamma {len(Gam)} vertices, common part {m}; elements {nel}, admissible pairs {pairs}, "
      f"independent position sets that are not labels {bad}, violations {viol}")
ok &= (bad == 0 and viol == 0)
bound = 0
for i in range(t):
    Wi = set(W[i]); best = None
    for pi, d in enumerate(gid):
        if Wi <= set(d.values()):
            b = spec['parts'][pi]['s'] - 1
            if best is None or b < best[0]: best = (b, spec['parts'][pi]['graph'])
    if best is None:
        print(f"colour {i}: |W_i| = {len(Wi)} is not inside one part: FAIL"); ok = False
    else:
        print(f"colour {i}: |W_i| = {len(Wi)}, inside {best[1]} (alpha <= {best[0]})"); bound += best[0]
print(f"RESULT {'OK' if ok else 'FAIL'}: independent side alpha <= {bound}; if also no K_{k+1} (clique_cert.py) then "
      f"R({k+1},{bound+1}) >= {len(F)+1}")
sys.exit(0 if ok else 1)
