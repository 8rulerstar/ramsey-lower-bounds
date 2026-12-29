"""Isomorphism test between Han's 52 representatives and the 52 window graphs of this folder.

Usage (from r55-srg45/): python postchecks/compare_han.py path/to/representatives.txt recheck/out/window52.g6
representatives.txt is Verification/reference/representatives.txt in the archive attached to
https://doi.org/10.5281/zenodo.25285242 (M.-S. Han, 2026). It is not copied here. It is only read as text. Needs networkx.
"""
import re, sys
import networkx as nx

def han(path):
    out = []
    for line in open(path):
        nums = [int(x) for x in line.split() if re.fullmatch(r'\d+', x)]
        if len(nums) < 22:
            continue
        a = nums[-22:]
        if all((a[i] >> j & 1) == (a[j] >> i & 1) for i in range(22) for j in range(22)):
            g = nx.empty_graph(22)
            g.add_edges_from((i, j) for i in range(22) for j in range(i) if a[i] >> j & 1)
            out.append(g)
    return out

H = han(sys.argv[1])
O = [nx.from_graph6_bytes(l.strip().encode()) for l in open(sys.argv[2]) if l.strip()]
hits = [[j for j, o in enumerate(O) if nx.faster_could_be_isomorphic(h, o) and nx.is_isomorphic(h, o)] for h in H]
one = all(len(x) == 1 for x in hits)
hit = len({x[0] for x in hits if x})
print('Han', len(H), 'this folder', len(O), 'each isomorphic to exactly one:', one, 'graphs of this folder matched:', hit)
sys.exit(0 if one and len(H) == len(O) == hit else 1)
