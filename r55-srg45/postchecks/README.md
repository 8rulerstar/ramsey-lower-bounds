# Checks made after release v1.9 (December 2026)

Three checks reported in the preprint [NR-2026.3074](https://nextrxiv.org/papers/NR-2026.3074). They do not repeat the gluing search.
The scripts were written with the help of an AI assistant (Claude, Anthropic).

| script | question | result | output |
|---|---|---|---|
| `gen_catalogue.cpp` | Are McKay's lists of (3,5,10)- and (4,4,11)-graphs complete? | generated without reading them: 313 and 546,356 graphs, symmetric difference 0 with the lists | `logs/gen_3_5_10.txt`, `logs/gen_4_4_11.txt` |
| `filter_margins.py` | Is any eigenvalue in the filters for K and B close to its threshold? | smallest distance 5.69e-7, tolerance 1e-9; 147 graphs K and 450,127 graphs B pass | `logs/filter_margins.txt` |
| `compare_han.py` | Are the 52 graphs published by M.-S. Han the same as the 52 window graphs here? | yes, one to one up to isomorphism | `logs/compare_han.txt` |

## Run

From `r55-srg45/`, each takes about a minute or less. Needs a C++ compiler, and Python 3 with numpy and networkx.

```bash
g++ -O2 -o gen_catalogue postchecks/gen_catalogue.cpp
./gen_catalogue 3 5 10 10:data/mckay/r35_10.g6
gunzip -c path/to/r44_11.g6.gz > r44_11.g6
./gen_catalogue 4 4 11 11:r44_11.g6
python postchecks/filter_margins.py path/to/r44_11.g6.gz
python postchecks/compare_han.py path/to/representatives.txt recheck/out/window52.g6
```

- `r44_11.g6.gz` is McKay's list, see `../README.md`.
- `representatives.txt` is `Verification/reference/representatives.txt` in the archive attached to
  https://doi.org/10.5281/zenodo.25285242. It is not copied here. SHA-256 of the file used:
  `3bfa3a6098d5f289188af4b1a38634d80c6d917aa94bfd25c990ddd150154608`.

## Limits

Han's 52 graphs were found under additional inequalities. The agreement says nothing about window graphs that violate them.
The completeness of Han's search was not checked.
