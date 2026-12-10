#!/usr/bin/env bash
# Build the banks (if absent) and run every arm on them, then print the comparison.
#   ./run_all.sh 1 2 3 4 5 6 7 8
# Needs: PY (a python with the mnemosyne core installed) and five adapter source trees (see setup_arms.sh):
#   MAIN_SRC  upstream main, unpatched                       (baseline)
#   R0_SRC    the PR as first posted (06aaf94)               (round 0)
#   R1_SRC    after the first round of review fixes (9a7ee79)
#   R2_SRC    after the second round (36f32db)
#   R3_SRC    after the third round (69dd618)
#   R4_SRC    after the fourth round (d127655)
#   R5_SRC    after the fifth round, the PR now (c8f1f4b)
# PYTHONHASHSEED is fixed because the beam breaks score ties in set order: without it
# two runs of the same unpatched code can differ by a few rows.
set -euo pipefail
: "${PY:?set PY to a python with mnemosyne installed}"
: "${MAIN_SRC:?}" "${R0_SRC:?}" "${R1_SRC:?}" "${R2_SRC:?}" "${R3_SRC:?}" "${R4_SRC:?}" "${R5_SRC:?}"
export MNEMOSYNE_FASTEMBED_CACHE_DIR="${MNEMOSYNE_FASTEMBED_CACHE_DIR:-$HOME/.cache/mnemosyne-bench/fastembed}"
clean() { env -i HOME="$HOME" PATH="$PATH" PYTHONHASHSEED=0 MNEMOSYNE_FASTEMBED_CACHE_DIR="$MNEMOSYNE_FASTEMBED_CACHE_DIR" "$@"; }
banks=()
for seed in "$@"; do
  bank="banks/seed${seed}"
  [ -f "$bank/bank.db" ] || clean "$PY" build_bank.py --seed "$seed" --out "$bank"
  clean "$PY" run_arm.py --bank "$bank" --arm main        --hermes-src "$MAIN_SRC" --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm main_repeat --hermes-src "$MAIN_SRC" --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm r0_on       --hermes-src "$R0_SRC"   --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm r1_on       --hermes-src "$R1_SRC"   --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm r2_on       --hermes-src "$R2_SRC"   --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm r3_off      --hermes-src "$R3_SRC"   --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm r3_on       --hermes-src "$R3_SRC"   --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm r4_off      --hermes-src "$R4_SRC"   --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm r4_on       --hermes-src "$R4_SRC"   --flag 1
  clean "$PY" run_arm.py --bank "$bank" --arm r5_off      --hermes-src "$R5_SRC"   --flag 0
  clean "$PY" run_arm.py --bank "$bank" --arm r5_on       --hermes-src "$R5_SRC"   --flag 1
  banks+=("$bank")
done
"$PY" compare.py --banks "${banks[@]}" --baseline main --arms main_repeat r0_on r1_on r2_on r3_off r3_on r4_off r4_on r5_off r5_on | tee results_summary.md
