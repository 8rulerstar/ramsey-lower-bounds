"""Write the two input graphs that are not stored here. Python 3.10+.
usage: python3 make_inputs.py [g78.218]
- inputs/T564.txt: the Taylor double cover of the Paley graph P(281), by the same rule as H204 = cover of P(101)
  in ../r7-12/build.py (564 vertices; a (9,9)-graph, checked by make_candidate.py with vpar over all roots).
- inputs/G218c.txt: the complement of colour 1 of graphs/g78.218 from https://github.com/milostatarevic/ramsey-numbers
  (M. Tatarevic's 218-vertex graph; not included, the source repository has no license). Only with the file argument."""
import sys, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent
SHA = {"T564.txt": "3866c35fb32e8369fe89ab83566e79a99fd92954903421476ba433c7ced8bc73",
       "G218c.txt": "4e7a21e0d31ca9a1d08f3f9eeada4abdf21588f29691780e74c33f780d0edc8a"}

def write(name, A, expect):
    txt = f"{len(A)}\n" + "\n".join("".join(map(str, r)) for r in A) + "\n"
    h = hashlib.sha256(txt.encode()).hexdigest()
    if h != expect: raise SystemExit(f"{name}: SHA-256 {h} differs from the expected {expect}")
    (ROOT / "inputs" / name).write_text(txt); print(f"inputs/{name}: {len(A)} vertices, SHA-256 {h}")

def taylor(p):
    qr = {x * x % p for x in range(1, p)}; N = 2 * p + 2; H = [[0] * N for _ in range(N)]
    def eh(a, b): H[a][b] = H[b][a] = 1
    for x in range(p):
        eh(2 * p, x); eh(2 * p + 1, p + x)
        for y in range(p):
            d = (x - y) % p
            if d == 0: continue
            if d in qr: eh(x, y); eh(p + x, p + y)
            else: eh(x, p + y)
    return H

write("T564.txt", taylor(281), SHA["T564.txt"])
if len(sys.argv) > 1:
    rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    n = len(rows); assert n == 218 and all(len(r) == n for r in rows)
    write("G218c.txt", [[0 if i == j else 1 - int(rows[i][j]) for j in range(n)] for i in range(n)], SHA["G218c.txt"])
