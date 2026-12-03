"""Independent verifier for the two Ramsey graph files. Python 3.10+."""

import gzip
import hashlib
import json
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "general-gluing"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read_graph(path):
    lines = path.read_text().splitlines()
    n, rows = int(lines[0]), lines[1:]
    check(
        len(rows) == n and all(len(r) == n and set(r) <= {"0", "1"} for r in rows),
        str(path),
    )
    check(all(rows[i][i] == "0" for i in range(n)), "loop")
    check(
        all(rows[i][j] == rows[j][i] for i, j in combinations(range(n), 2)), "asymmetry"
    )
    return rows


def clique(graph, pool, size):
    if size == 1:
        return bool(pool)
    while pool.bit_count() >= size:
        first = pool & -pool
        pool ^= first
        if clique(graph, pool & graph[first.bit_length() - 1], size - 1):
            return True
    return False


def base_checks(rows, red, blue):
    mask = (1 << len(rows)) - 1
    edges = [int(row[::-1], 2) for row in rows]
    nonedges = [mask ^ (1 << i) ^ nb for i, nb in enumerate(edges)]
    check(not clique(edges, mask, red), f"base has a {red}-clique")
    check(not clique(nonedges, mask, blue), f"base has an independent {blue}-set")


def relations(n, a, b):
    if a == b:
        return "same"
    d = min((b - a) % n, (a - b) % n)
    if n == 7:
        return "P" if d == 1 else "Q"
    return {1: "Q", 2: "Q", 3: "P", 4: "P", 5: "Q", 6: "empty"}[d]


def load_certificate(n):
    if n == 7:
        key = json.loads((BASE / "spec_R8_18.json").read_text())["colouring"]
        source = json.loads((BASE / "colourings.json").read_text())[key]
        colour = source["col"]
        layer, side = {0, 1, 3, 4}, 2
        allowed, other = {0, 1}, 2
    else:
        source = json.loads((ROOT / "colouring12.json").read_text())
        check(
            source["n"] == 12
            and source["layer"] == list(range(7))
            and source["side"] == 7,
            "12-position layer and side",
        )
        for kind, field in (("P", "p_differences"), ("Q", "q_differences")):
            check(
                source[field] == [i for i in range(n) if relations(n, 0, i) == kind],
                "12-position differences",
            )
        colour = source["label_colours"]
        layer, side = set(range(7)), 7
        allowed, other = {0, 1, 2}, 3
    palette = {tuple(map(int, k.split(","))): set(v) for k, v in colour.items()}
    sites = range(n)
    labels = {
        A
        for t in range(1, n + 1)
        for A in combinations(sites, t)
        if all(relations(n, a, b) != "P" for a, b in combinations(A, 2))
    }
    check(labels == palette.keys(), "incomplete label coverage")
    check(
        all(
            len(palette[A]) >= len(A) and palette[A] <= allowed | {other}
            for A in labels
        ),
        "colours",
    )
    check(
        all(palette[A] <= allowed for A in labels if set(A) <= layer), "private layer"
    )
    check(palette[(side,)] == {other}, "private side")
    sep = 0
    for A, B in combinations(labels, 2):
        if all(relations(n, a, b) in {"empty", "P"} for a, b in product(A, B)):
            check(palette[A].isdisjoint(palette[B]), "separated labels")
            sep += 1
    three = list(product(range(3), sites))

    def adjacent(x, y):
        j, a = x
        k, b = y
        r = relations(n, a, b)
        return r == "P" if j == k else r in {"Q", "same"}

    masks = [sum(1 << i for i, y in enumerate(three) if adjacent(x, y)) for x in three]
    check(not clique(masks, (1 << len(three)) - 1, 5), "five-clique in three fibres")
    return layer, side, len(labels), sep


def matrix_check(H, G, hmap, n, target):
    layer, side, label_count, sep_count = load_certificate(n)
    m = len(hmap)
    # Number the common vertices first, then the private vertices of H and G.
    h_order = hmap + [i for i in range(len(H)) if i not in hmap]

    def original(j, k):
        if max(j, k) < len(H):
            return H[h_order[j]][h_order[k]] == "1"
        if min(j, k) >= len(H) or min(j, k) < m:
            a, b = (i if i < m else i - len(H) + m for i in (j, k))
            return G[a][b] == "1"
        return False

    positions = [range(n)] * m + [sorted(layer)] * (len(H) - m) + [[side]] * (len(G) - m)
    vertices = [(j, a) for j, choices in enumerate(positions) for a in choices]
    pair_type = [[relations(n, a, b) for b in range(n)] for a in range(n)]
    size = len(vertices)
    raw = gzip.decompress((ROOT / f"R8_{target}_{size}.txt.gz").read_bytes())
    rows = raw.decode("ascii").splitlines()
    check(len(rows) == size + 1 and int(rows[0]) == size, "output order")
    ones = 0
    for row, (j, a) in zip(rows[1:], vertices):
        s = []
        for k, b in vertices:
            r = pair_type[a][b]
            hit = (r == "P" and j == k) or (r in {"same", "Q"} and original(j, k))
            s.append("1" if hit else "0")
        check(row == "".join(s), "product mismatch")
        ones += row.count("1")
    print(
        f"R(8,{target}) >= {size+1}; n={size}, edges={ones//2}, labels={label_count}, separated={sep_count}"
    )
    print("matrix SHA-256", hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    H, P, original_G = [
        read_graph(BASE / filename) for filename in ("H204.txt", "P101.txt", "G114.txt")
    ]
    G = read_graph(ROOT / "G113cone.txt")
    check(
        tuple(map(len, (H, P, original_G, G))) == (204, 101, 114, 113), "input orders"
    )
    hmap = [*range(101), 202]
    check(all(H[i][:101] == P[i] == original_G[i][:101] for i in range(101)), "P101")
    private_fives = [
        A
        for A in combinations(range(101, 114), 5)
        if all(original_G[i][j] == "0" for i, j in combinations(A, 2))
    ]
    check(
        len(private_fives) == 44 and all(107 in A or 108 in A for A in private_fives),
        "deletions",
    )
    keep = [*range(101), None, *(i for i in range(101, 114) if i not in (107, 108))]
    for a, i in enumerate(keep):
        for b, j in enumerate(keep):
            if i is None or j is None:
                x = j if i is None else i
                bit = "1" if x is not None and x < 101 else "0"
            else:
                bit = original_G[i][j]
            check(G[a][b] == bit, "modified side reconstruction")
    check(
        all(H[i][j] == G[a][b] for a, i in enumerate(hmap) for b, j in enumerate(hmap)),
        "common part",
    )
    base_checks(H, 7, 7)
    base_checks(G, 7, 6)
    print("base constraints and the common 102-vertex induced subgraph verified")
    matrix_check(H, G, hmap, 7, 18)
    matrix_check(H, G, hmap, 12, 24)
    six = (0, 1, 5, 6, 22, 141)
    check(all(H[a][b] == "1" for a, b in combinations(six, 2)), "induced K6 in H204")
    print("R(8,20) >= 1459 by the 12-position formula with G=M=K6")
