#!/usr/bin/env bash
# usage: gen-loop.sh <repo> <out>   — renders every dialect for every archetype,
# mirroring tools/sync.sh's first-owner dedup rule. Writes only under <out>.
# bash-3.2-safe: no associative arrays (A1's `declare -A` recipe fails on macOS).
set -euo pipefail
R="$1"; OUT="$2"; mkdir -p "$OUT"
cd "$R"
seen_names=" "; seen_files=" "
for s in spec-build spec-define spec-design spec-discover spec-release spec-review spec-ship; do
  owned=""; for f in skills/$s/agents/*.md; do b="${f##*/}"
    if [[ "$seen_names" == *" $b "* ]]; then
      first=$(awk -v n="$b" 'NR>0{for(i=1;i<=NF;i++) if($i==n) print i}' /dev/null; true)
      # positional lookup: index of $b in seen_names
      idx=1; found=""; for n in $seen_names; do [ "$n" = "$b" ] && { k=1; for p in $seen_files; do [ $k -eq $idx ] && found="$p"; k=$((k+1)); done; }; idx=$((idx+1)); done
      cmp -s "$found" "$f" || { echo "REFUSE archetype $b — $s differs"; exit 1; }; continue; fi
    seen_names="$seen_names$b "; seen_files="$seen_files$f "; owned="$owned,$b"; done
  owned="${owned#,}"; [ -n "$owned" ] || continue
  echo "== $s: $owned"
  python3 tools/omp-defs.py --skill-dir "skills/$s" --only "$owned" --out "$OUT/omp"
  for t in opencode droid kilo agy; do python3 tools/agent-defs.py --target "$t" --skill-dir "skills/$s" --only "$owned" --out "$OUT/$t"; done
done
