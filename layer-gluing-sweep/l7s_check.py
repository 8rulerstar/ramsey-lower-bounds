"""Second check of the three seven-position-layer graphs with the code of ../seven-position-gluing/check.py.
It imports that checker's relation table, certificate check and clique search, and widens its matrix comparison
from the two fixed inputs there to the inputs named in inputs/spec_<name>.json. Python 3.10+.
usage: python3 l7s_check.py r7_24 r8_23 [r8_28]    (r8_28 needs inputs/G218c.txt, written by make_inputs.py)"""
import gzip, hashlib, json, sys
sys.dont_write_bytecode = True   # do not leave a cache in ../seven-position-gluing
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "seven-position-gluing"))
from check import check, read_graph, base_checks, relations, load_certificate   # noqa: E402

def matrix_check(name):
    spec = json.loads((ROOT / "inputs" / f"spec_{name}.json").read_text())
    check(spec["colouring"] == "Z12grid-L7S" and len(spec["parts"]) == 2, "seven-position layer spec")
    ph, pg = spec["parts"]; k = spec["k"]
    H = read_graph(ROOT / "inputs" / ph["graph"]); G = read_graph(ROOT / "inputs" / pg["graph"])
    hmap, gmap = ph["map"], pg["map"]; m = len(hmap)
    check(gmap == list(range(m)), "common part is the first m vertices of the side graph")
    check(all(H[i][j] == G[a][b] for a, i in enumerate(hmap) for b, j in enumerate(hmap)), "common induced subgraph")
    base_checks(H, k, ph["s"]); base_checks(G, k, pg["s"])
    print(f"{name}: inputs are ({k},{ph['s']}) on {len(H)} and ({k},{pg['s']}) on {len(G)} vertices, common part m={m}")
    n = 12
    layer, side, label_count, sep_count = load_certificate(n)
    h_order = hmap + [i for i in range(len(H)) if i not in hmap]
    def original(j, l):
        if max(j, l) < len(H):
            return H[h_order[j]][h_order[l]] == "1"
        if min(j, l) >= len(H) or min(j, l) < m:
            a, b = (i if i < m else i - len(H) + m for i in (j, l))
            return G[a][b] == "1"
        return False
    positions = [range(n)] * m + [sorted(layer)] * (len(H) - m) + [[side]] * (len(G) - m)
    vertices = [(j, a) for j, choices in enumerate(positions) for a in choices]
    pair_type = [[relations(n, a, b) for b in range(n)] for a in range(n)]
    size = len(vertices)
    gfile = ROOT / "graphs" / f"R{name[1:]}_{size}.txt.gz"
    raw = gzip.decompress(gfile.read_bytes()); rows = raw.decode("ascii").splitlines()
    check(len(rows) == size + 1 and int(rows[0]) == size, "output order")
    ones = 0
    for row, (j, a) in zip(rows[1:], vertices):
        s = "".join("1" if ((pair_type[a][b] == "P" and j == l) or (pair_type[a][b] in {"same", "Q"} and original(j, l))) else "0"
                    for l, b in vertices)
        check(row == s, "product mismatch")
        ones += row.count("1")
    alpha = 3 * (ph["s"] - 1) + (pg["s"] - 1)
    print(f"{name}: R({k + 1},{alpha + 1}) >= {size + 1}; n={size}, edges={ones // 2}, labels={label_count}, separated={sep_count}")
    print(f"{name}: matrix SHA-256 {hashlib.sha256(raw).hexdigest()}")

if __name__ == "__main__":
    for name in sys.argv[1:]:
        matrix_check(name)
