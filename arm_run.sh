#!/usr/bin/env bash
# Run named arms on banks, in parallel.   ./arm_run.sh "<arm:src:flag> ..." seed9 seed10 ...
# Example item: r4_on:.arms/r4_src:1
set -uo pipefail
ITEMS="$1"; shift
: "${PY:?}"
export MNEMOSYNE_FASTEMBED_CACHE_DIR="${MNEMOSYNE_FASTEMBED_CACHE_DIR:-$HOME/.cache/mnemosyne-bench/fastembed}"
run_one() {
  seed="$1"; IFS=: read -r arm src flag <<< "$2"
  nice -n 10 env -i HOME="$HOME" PATH="$PATH" PYTHONHASHSEED=0 MNEMOSYNE_FASTEMBED_CACHE_DIR="$MNEMOSYNE_FASTEMBED_CACHE_DIR" \
    "$PY" run_arm.py --bank "banks/$seed" --arm "$arm" --hermes-src "$PWD/$src" --flag "$flag" > ".local/arm_${seed}_${arm}.log" 2>&1 \
    || echo "ARM_FAIL $seed $arm"
}
export -f run_one; export PY
for seed in "$@"; do for item in $ITEMS; do echo "$seed $item"; done; done | xargs -P 4 -L 1 bash -c 'run_one $0 $1'
echo ARMS_DONE
