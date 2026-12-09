#!/usr/bin/env bash
# Build the four adapter source trees that run_all.sh compares, from git refs of a Mnemosyne clone.
#   ./setup_arms.sh /path/to/mnemosyne-clone [MAIN_REF] [PREFIX_REF] [FIX_REF] [MID_REF]
# Defaults: the commits listed in RUN_NOTES.md (upstream main 089369d, the PR as first posted 06aaf94, the PR now 36f32db,
# the PR after the first round of review fixes 9a7ee79).
# The clone needs those commits: the PR branch and an `upstream` remote that points at mnemosyne-oss/mnemosyne, fetched.
set -euo pipefail
clone="${1:?path to a Mnemosyne clone}"
# Defaults pin the exact commits behind the published numbers (see RUN_NOTES.md).
main_ref="${2:-089369d60f80172ffc1e35dfa2740723b5e1fcc9}"
prefix_ref="${3:-06aaf942c395b1ade630a826320e63bcc65cc61c}"
fix_ref="${4:-36f32db4b5ba27ad1c032ca0f79249f564c8fa5c}"
mid_ref="${5:-9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f}"
here="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$here/.arms"
for pair in "main_src:$main_ref" "prefix_src:$prefix_ref" "mid_src:$mid_ref" "fix_src:$fix_ref"; do
  dir="${pair%%:*}"; ref="${pair#*:}"
  mkdir -p "$here/.arms/$dir"
  git -C "$clone" archive "$ref" integrations/hermes/src | tar -x -C "$here/.arms/$dir" --strip-components=3
  echo "$dir <- $ref ($(git -C "$clone" rev-parse --short "$ref"))"
done
