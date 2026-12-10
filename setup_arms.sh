#!/usr/bin/env bash
# Build the five adapter source trees that run_all.sh compares, from git refs of a Mnemosyne clone.
#   ./setup_arms.sh /path/to/mnemosyne-clone [MAIN_REF] [R0_REF] [R1_REF] [R2_REF] [R3_REF]
# Defaults pin the exact commits behind the published numbers (see RUN_NOTES.md):
#   main  089369d  upstream main, unpatched
#   r0    06aaf94  the PR as first posted
#   r1    9a7ee79  after the first round of review fixes
#   r2    36f32db  after the second round
#   r3    69dd618  after the third round
#   r4    d127655  after the fourth round
#   r5    c8f1f4b  after the fifth round, the PR now
# The clone needs those commits: the PR branch and an `upstream` remote that points at mnemosyne-oss/mnemosyne, fetched.
set -euo pipefail
clone="${1:?path to a Mnemosyne clone}"
main_ref="${2:-089369d60f80172ffc1e35dfa2740723b5e1fcc9}"
r0_ref="${3:-06aaf942c395b1ade630a826320e63bcc65cc61c}"
r1_ref="${4:-9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f}"
r2_ref="${5:-36f32db4b5ba27ad1c032ca0f79249f564c8fa5c}"
r3_ref="${6:-69dd618cb4a046255467bfd4a43282995c857975}"
r4_ref="${7:-d1276556e1aef9ce702641c29ccb97d6fd3944b8}"
r5_ref="${8:-c8f1f4baf603a72543a9b865be728e25591df572}"
here="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$here/.arms"
for pair in "main_src:$main_ref" "r0_src:$r0_ref" "r1_src:$r1_ref" "r2_src:$r2_ref" "r3_src:$r3_ref" "r4_src:$r4_ref" "r5_src:$r5_ref"; do
  dir="${pair%%:*}"; ref="${pair#*:}"
  mkdir -p "$here/.arms/$dir"
  git -C "$clone" archive "$ref" integrations/hermes/src | tar -x -C "$here/.arms/$dir" --strip-components=3
  echo "$dir <- $ref ($(git -C "$clone" rev-parse --short "$ref"))"
done
