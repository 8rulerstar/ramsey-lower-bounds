#!/bin/sh
# Rebuild and check the eight graphs of this folder. Usage: sh check.sh [--full]
# Put g78.218 (see make_inputs.py) in this folder to include R(8,27) and R(8,28); without it they are skipped.
# --full adds the all-roots clique search on every graph (vpar). It takes much longer (see README, "Checks").
# Each step prints OK or FAIL; the last line says how many steps failed and how many graphs were skipped. Needs cc and python3 (3.10+).
cd "$(dirname "$0")" || exit 1
export PYTHONDONTWRITEBYTECODE=1   # leave no cache in this or the neighbouring folders
mkdir -p build out
fails=0; skipped=0
step() { # step <title> <command...>: run, keep the output in out/<title>.log, print OK or FAIL
  t=$1; shift
  if "$@" > "out/$t.log" 2>&1; then echo "OK    $t"; else echo "FAIL  $t (out/$t.log)"; fails=$((fails + 1)); fi
}
[ -x build/verify ] || cc -O3 -o build/verify ../general-gluing/verify.c
[ -x build/vpar ] || cc -O3 -o build/vpar ../general-gluing/vpar.c
[ -x build/vpar2560 ] || cc -O3 -o build/vpar2560 ../twelve-copies/vpar2560.c
if [ -f g78.218 ]; then python3 make_inputs.py g78.218; else python3 make_inputs.py; fi || exit 1
# name:graph:second check:claimed bound (the independent-side step must print exactly this bound)
for c in r7_23:R7_23_1264:pub:'R(7,23) >= 1265' r7_24:R7_24_1303:l7s:'R(7,24) >= 1304' r8_15:R8_15_876:pub:'R(8,15) >= 877' \
         r8_16:R8_16_913:pub:'R(8,16) >= 914' r8_23:R8_23_1694:l7s:'R(8,23) >= 1695' r8_27:R8_27_2504:pub:'R(8,27) >= 2505' \
         r8_28:R8_28_2546:l7s:'R(8,28) >= 2547' r10_16:R10_16_1416:pub:'R(10,16) >= 1417'; do
  name=${c%%:*}; rest=${c#*:}; g=${rest%%:*}; rest=${rest#*:}; second=${rest%%:*}; claim=${rest#*:}
  case $name in r8_27|r8_28) [ -f inputs/G218c.txt ] || { echo "skip  $name (no g78.218)"; skipped=$((skipped + 1)); continue; } ;; esac
  gunzip -c "graphs/$g.txt.gz" > "out/$g.txt"
  step "${name}_independent_side" sh -c 'python3 make_candidate.py .. "$1" "$2" && grep -q "^RESULT OK: .* then $3\$" "out/$4_independent_side.log"' sh "inputs/spec_$name.json" "out/rebuilt_$g.txt" "$claim" "$name"
  step "${name}_same_matrix" cmp "out/$g.txt" "out/rebuilt_$g.txt"
  step "${name}_clique_side" python3 clique_cert.py .. "inputs/spec_$name.json" "out/$g.txt"
  if [ "$second" = pub ]; then step "${name}_public_tools" python3 pubcheck.py .. "inputs/spec_$name.json" "out/$g.txt" "out/pub_$name"
  else step "${name}_seven_position_checker" python3 l7s_check.py "$name"; fi
  if [ "$1" = "--full" ]; then
    k=$(python3 -c "import json; print(json.load(open('inputs/spec_$name.json'))['k'] + 1)"); n=$(head -1 "out/$g.txt")
    bin=build/vpar; [ "$n" -gt 1280 ] && bin=build/vpar2560
    step "${name}_all_roots_K$k" sh -c "$bin $k out/$g.txt 0 0 $n | tee /dev/stderr | grep -q '^NONE'"
  fi
done
echo "failed steps: $fails, graphs skipped: $skipped"
[ $fails -eq 0 ]
