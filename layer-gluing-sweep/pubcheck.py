"""Second, independent check of a candidate with the tools of the public repository (ramsey-lower-bounds), which were
written before this experiment and share no code with glue.py.
python3 pubcheck.py REPO myspec.json F.txt WORKDIR      (REPO = the root of ramsey-lower-bounds)
 - DG designs on the Z_7 / Z_12 patterns of general-gluing (Z7-T2S, Z7-3S, Z12-...): rebuild with general-gluing/gluegen.py
   (must be byte-identical to F.txt) and run general-gluing/certifyDgen.py on F.txt.
 - D1: rebuild with r8-12/patglue.py (other vertex order: compared through the explicit bijection), then r8-12/certifyD1.py.
 - Z12grid-L7S: no general public checker exists (seven-position-gluing/check.py is tied to its two graphs): reported as skipped.
Not run with -I: the public scripts import their neighbours from their own directory. Inputs are our own graph files."""
import sys, os, json, shutil, subprocess, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glue
PUB, specfn, ffn, work = sys.argv[1:5]
base = os.path.dirname(os.path.abspath(specfn)); spec = json.load(open(specfn)); k = spec['k']; name = spec['colouring']
os.makedirs(work, exist_ok=True)
sha = lambda fn: hashlib.sha256(open(fn, 'rb').read()).hexdigest()
if name == 'Z12grid-L7S':
    print('SKIP: no general public checker for the grid pattern'); sys.exit(0)
for p in spec['parts']: shutil.copy(os.path.join(base, p['graph']), work)
mapsfn = os.path.join(work, 'maps.txt')
open(mapsfn, 'w').write('\n'.join(' '.join(map(str, p['map'])) for p in spec['parts']) + '\n')
if name == 'D1':
    sys.path.insert(0, os.path.join(PUB, 'r8-12')); import patglue
    Gs = [patglue.read_graph(os.path.join(work, p['graph'])) for p in spec['parts']]
    maps = [list(p['map']) for p in spec['parts']]
    n, adj, info = patglue.build(Gs, maps, sides=(0, 1), npos=4, ipairs={frozenset((0, 1)), frozenset((2, 3))})
    assert info['induced'], 'copies of M are not induced'
    pubfn = os.path.join(work, 'F_public_layout.txt')
    open(pubfn, 'w').write(f"{n}\n" + "\n".join("".join(map(str, r)) for r in adj) + "\n")
    # bijection: our vertex (Gamma-vertex g, position c)  <->  public vertex (copy c, local id)
    m = len(maps[0]); nF, F = glue.read_graph(ffn)
    parts = [(len(G), None, mp) for G, mp in zip(Gs, maps)]
    ours = [(j, c) for j in range(m) for c in range(4)]
    for pi in (0, 1):
        inM = set(maps[pi]); ours += [(('priv', pi, v), pi) for v in range(len(Gs[pi])) if v not in inM]
    assert len(ours) == nF == n, (len(ours), nF, n)
    pubindex = {}
    for idx, (c, j, v) in enumerate(info['V']):
        key = (j, c) if j is not None else (('priv', c, v), c)       # sides are (0,1): copy c carries part c
        pubindex[key] = idx
    perm = [pubindex[x] for x in ours]
    mism = sum(1 for a in range(n) for b in range(a) if adj[perm[a]][perm[b]] != ((F[a] >> b) & 1))
    print(f"public patglue build: {n} vertices; equal to {os.path.basename(ffn)} under the layout bijection: mismatches {mism}")
    r = subprocess.run([sys.executable, os.path.join(PUB, 'r8-12', 'certifyD1.py'), os.path.join(work, spec['parts'][0]['graph']),
                        os.path.join(work, spec['parts'][1]['graph']), mapsfn, pubfn], capture_output=True, text=True)
    print('certifyD1.py:', ' | '.join(r.stdout.strip().splitlines()[-3:])[:400], '| exit', r.returncode, r.stderr.strip()[-200:])
    sys.exit(0 if (mism == 0 and r.returncode == 0) else 1)
key = 'Z7-T2S|(((0, 1, 3, 4), (0, 1)), ((2,), (2,)))' if name == 'Z7-T2S' else name
allc = json.load(open(os.path.join(PUB, 'general-gluing', 'colourings.json'))); ent = allc[key]
shutil.copy(os.path.join(PUB, 'general-gluing', 'colourings.json'), work)
pspec = {"pattern": ent['N'], "M": len(spec['parts'][0]['map']),
         "parts": [{"graph": p['graph'], "map": f"maps.txt:{i}", "S": list(S)} for i, (p, (S, B)) in enumerate(zip(spec['parts'], ent['design']))],
         "colours": [list(B) for S, B in ent['design']], "colouring": key}
pfn = os.path.join(work, 'spec_public.json'); json.dump(pspec, open(pfn, 'w'))
out = os.path.join(work, 'F_gluegen.txt')
r = subprocess.run([sys.executable, os.path.join(PUB, 'general-gluing', 'gluegen.py'), pfn, out], capture_output=True, text=True)
same = (r.returncode == 0 and sha(out) == sha(ffn))
print(f"gluegen.py rebuild: exit {r.returncode}, byte-identical to {os.path.basename(ffn)}: {same} {r.stderr.strip()[-200:]}")
svals = []; fams = []
for i in range(ent['t']):
    pi = [x for x, (S, B) in enumerate(ent['design']) if i in B][0]
    svals.append(str(spec['parts'][pi]['s'])); fams.append(os.path.join(work, spec['parts'][pi]['graph']))
r2 = subprocess.run([sys.executable, os.path.join(PUB, 'general-gluing', 'certifyDgen.py'), pfn, ffn] + svals + fams, capture_output=True, text=True)
print('certifyDgen.py:', ' | '.join(r2.stdout.strip().splitlines()[-6:])[:900], '| exit', r2.returncode, r2.stderr.strip()[-300:])
sys.exit(0 if (same and r2.returncode == 0) else 1)
