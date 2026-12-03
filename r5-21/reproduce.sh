#!/bin/sh
# Check the 447-vertex graph (R(5,21) >= 448) and the earlier 444-vertex graph for K5 and, if r55_42some.g6 is present,
# rebuild both and check the hypotheses of the construction (G384 is a (5,17)-graph, the two H42 graphs are
# (5,5)-graphs, the common parts satisfy the condition of Theorem 3). Needs a C compiler and python3. About 2 minutes.
# The independent-set side of the glued graphs is not checked directly (see README).
set -e
cd "$(dirname "$0")"
sha256() { if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$@"; else sha256sum "$@"; fi; }
sha256 -c SHA256SUMS
cc -O3 -o verify verify.c
cc -O3 -o vpar vpar.c
./vpar 5 R5_21_447.txt 0 0 447                           # no K5 (all roots)
./vpar 5 R5_21_444.txt 0 0 444                           # no K5 (all roots)
python3 alpha_bruteforce.py                              # alpha(F) <= alpha(G) + alpha(H) on small random cases
if python3 alpha_bruteforce.py --control >/dev/null; then echo "FAIL: control not detected"; exit 1; fi
echo "control (no w-H edges) detected as expected"
if [ -f r55_42some.g6 ]; then
  echo "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb  r55_42some.g6" | sha256 -c
  python3 build.py r55_42some.g6 rebuilt.txt             # writes G384.txt and H42.txt (graph number 2)
  cmp rebuilt.txt R5_21_444.txt || { echo "FAIL: rebuilt 444-vertex graph differs"; exit 1; }
  echo "rebuilt graph matches R5_21_444.txt"
  ./vpar 5 G384.txt 0 0 384                              # G384: no K5
  ./vpar 17 G384.txt 1 0 384                             # G384: no independent 17-set (about 1.5 minutes)
  ./verify 5 5 H42.txt                                   # graph number 2 (444-vertex graph): no K5, no independent 5-set
  python3 thm3_check.py 5 G384.txt r55_42some.g6:28 common_part_447.txt rebuilt447.txt   # checker 1
  cmp rebuilt447.txt R5_21_447.txt || { echo "FAIL: rebuilt 447-vertex graph differs"; exit 1; }
  echo "rebuilt graph matches R5_21_447.txt"
  python3 check447.py G384.txt r55_42some.g6 28 common_part_447.txt R5_21_447.txt          # checker 2
  python3 -c "import sys; s=[l.strip() for l in open('r55_42some.g6') if l.strip()][28]; n=ord(s[0])-63
b=iter([(ord(c)-63>>(5-i))&1 for c in s[1:] for i in range(6)]); A=[[0]*n for _ in range(n)]
for j in range(1,n):
    for i in range(j):
        if next(b): A[i][j]=A[j][i]=1
open('H42_28.txt','w').write(str(n)+'\\n'+'\\n'.join(''.join(map(str,r)) for r in A)+'\\n')"
  ./verify 5 5 H42_28.txt                                # graph number 28: no K5, no independent 5-set
else
  echo "r55_42some.g6 not found: skipping the rebuilds and the hypothesis checks (see README)"
fi
