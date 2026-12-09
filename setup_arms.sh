#!/usr/bin/env bash
# Build the three adapter source trees that run_all.sh compares, from git refs of a Mnemosyne clone.
#   ./setup_arms.sh /path/to/mnemosyne-clone [MAIN_REF] [PREFIX_REF] [FIX_REF]
# Defaults: the commits listed in RUN_NOTES.md (upstream main 089369d, the PR as first posted 06aaf94, the PR after the fixes 9a7ee79).
# The clone needs those commits: the PR branch and an `upstream` remote that points at mnemosyne-oss/mnemosyne, fetched.
set -euo pipefail
clone="${1:?path to a Mnemosyne clone}"
# Defaults pin the exact commits behind the published numbers (see RUN_NOTES.md).
main_ref="${2:-089369d60f80172ffc1e35dfa2740723b5e1fcc9}"
prefix_ref="${3:-06aaf942c395b1ade630a826320e63bcc65cc61c}"
fix_ref="${4:-9a7ee79a43c9b0e8fcc6de94650ead4b2b234b7f}"
here="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$here/.arms"
for pair in "main_src:$main_ref" "prefix_src:$prefix_ref" "fix_src:$fix_ref"; do
  dir="${pair%%:*}"; ref="${pair#*:}"
  mkdir -p "$here/.arms/$dir"
  git -C "$clone" archive "$ref" integrations/hermes/src | tar -x -C "$here/.arms/$dir" --strip-components=3
  echo "$dir <- $ref ($(git -C "$clone" rev-parse --short "$ref"))"
done
