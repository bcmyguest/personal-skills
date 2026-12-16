#!/bin/sh
# Fail when a skill's copy of the code-taste rules differs from prune-code's source.
src=skills/prune-code/references/code-taste.md
for s in judge-pr babysit-pr; do
  cmp -s "$src" "skills/$s/references/code-taste.md" || { echo "skills/$s/references/code-taste.md differs; run: cp $src skills/$s/references/"; exit 1; }
done
