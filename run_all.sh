#!/usr/bin/env bash
# Build the banks (if absent) and run every arm on them, then print the comparison.
#   ./run_all.sh 1 2 3 4 5 6 7 8
# Needs: PY (a python with the mnemosyne core installed) and four adapter source trees:
#   MAIN_SRC   upstream main, unpatched               (baseline)
#   PREFIX_SRC the PR as first posted (06aaf94)       (before the review fixes)
#   MID_SRC    the PR after the first round of fixes  (9a7ee79)
#   FIX_SRC    the PR now (36f32db)                   (after the second round)
# PYTHONHASHSEED is fixed because the beam breaks score ties in set order: without it
# two runs of the same unpatched code can differ by a few rows.
set -euo pipefail
: "${PY:?set PY to a python with mnemosyne installed}"
: "${MAIN_SRC:?}" "${PREFIX_SRC:?}" "${MID_SRC:?}" "${FIX_SRC:?}"
export MNEMOSYNE_FASTEMBED_CACHE_DIR="${MNEMOSYNE_FASTEMBED_CACHE_DIR:-$HOME/.cache/mnemosyne-bench/fastembed}"
clean() { env -i HOME="$HOME" PATH="$PATH" PYTHONHASHSEED=0 MNEMOSYNE_FASTEMBED_CACHE_DIR="$MNEMOSYNE_FASTEMBED_CACHE_DIR" "$@"; }
banks=()
for seed in "$@"; do
  bank="banks/seed${seed}"
  [ -f "$bank/bank.db" ] || clean "$PY" build_bank.py --seed "$seed" --out "$bank"
  clean "$PY" run_arm.py --bank "$bank" --arm main        --hermes-src "$MAIN_SRC"   --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm main_repeat --hermes-src "$MAIN_SRC"   --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm prefix_on   --hermes-src "$PREFIX_SRC" --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm mid_on      --hermes-src "$MID_SRC"    --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm fix_off     --hermes-src "$FIX_SRC"    --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm fix_on      --hermes-src "$FIX_SRC"    --flag 1
  banks+=("$bank")
done
"$PY" compare.py --banks "${banks[@]}" --baseline main --arms main_repeat prefix_on mid_on fix_off fix_on | tee results_summary.md
