#!/usr/bin/env bash
# validate.sh — exercise every kit surface a validator will use, end to end,
# from a fresh process, without touching the real $HOME or the source repo.
#
# usage: bash validate.sh <repo-path>
#
# Steps (each a PASS/FAIL line; exit 1 if any FAIL):
#   a. copy the repo (rsync -a, no .git / __pycache__) to a temp dir
#   b. generator loop -> <out>/gen/{omp,opencode,droid,kilo,agy}
#   c. HOME=<temp home> tools/sync.sh  (install; opencode/droid/kilo roots
#      pre-created) then HOME=<temp home> tools/sync.sh --check
#   d. drift-check, kit-rules --check, parity --check,
#      plugin-manifest --check, evals list, spec-design check.py (mini-spec)
#   e. one-line summary
#
# Writes only under <out> (default: /tmp/sdk-validate.<pid>; override with
# VALIDATE_OUT). Reads <repo> only. No model run, no network, no $HOME use.
set -euo pipefail

REPO="${1:?usage: validate.sh <repo-path>}"
REPO="$(cd "$REPO" && pwd)"
OUT="${VALIDATE_OUT:-$(mktemp -d "${TMPDIR:-/tmp}/sdk-validate.XXXXXX")}"
mkdir -p "$OUT"
LOG="$OUT/validate.log"
PASS=0; FAIL=0
T0=$SECONDS

log() { printf '%s\n' "$*" | tee -a "$LOG"; }
step() {  # step <name> <cmd...>  -> PASS/FAIL line + per-step log
  local name="$1"; shift
  local f="$OUT/step-$(echo "$name" | tr -c 'A-Za-z0-9._-' '_').log"
  local rc=0
  ("$@") >"$f" 2>&1 || rc=$?
  if [ "$rc" -eq 0 ]; then PASS=$((PASS+1)); log "PASS  $name  ($f)"
  else FAIL=$((FAIL+1)); log "FAIL  $name  exit=$rc ($f)"; tail -n 5 "$f" | sed 's/^/      | /' | tee -a "$LOG"; fi
  return 0
}

log "validate.sh — repo: $REPO"
log "out: $OUT"

# --- a. copy -----------------------------------------------------------------
COPY="$OUT/repo"
mkdir -p "$COPY"
rsync -a --exclude .git --exclude __pycache__ --exclude '.DS_Store' "$REPO/" "$COPY/"
log "copied repo -> $COPY ($(find "$COPY" -type f | wc -l | tr -d ' ') files)"

# --- b. generators -----------------------------------------------------------
GEN="$OUT/gen"; mkdir -p "$GEN"
# the loop is written to a helper file (bash-3.2 safe: no assoc arrays); it
# mirrors tools/sync.sh's first-owner dedup rule (sync.sh:664-668, :728-741).
GEN_LOOP="$OUT/gen-loop.sh"
cat > "$GEN_LOOP" <<'EOF'
#!/usr/bin/env bash
# usage: gen-loop.sh <repo> <out>  — renders every dialect for every archetype
set -euo pipefail
cd "$1"; OUT="$2"; mkdir -p "$OUT"
seen_names=" "; seen_files=" "
for s in spec-build spec-define spec-design spec-discover spec-release spec-review spec-ship; do
  owned=""
  for f in skills/$s/agents/*.md; do
    b="${f##*/}"
    if [[ "$seen_names" == *" $b "* ]]; then
      idx=1; found=""
      for n in $seen_names; do
        if [ "$n" = "$b" ]; then k=1; for p in $seen_files; do [ $k -eq $idx ] && found="$p"; k=$((k+1)); done; fi
        idx=$((idx+1))
      done
      cmp -s "$found" "$f" || { echo "REFUSE archetype $b — $s differs"; exit 1; }
      continue
    fi
    seen_names="$seen_names$b "; seen_files="$seen_files$f "; owned="$owned,$b"
  done
  owned="${owned#,}"; [ -n "$owned" ] || continue
  echo "== $s: $owned"
  python3 tools/omp-defs.py --skill-dir "skills/$s" --only "$owned" --out "$OUT/omp"
  for t in opencode droid kilo agy; do
    python3 tools/agent-defs.py --target "$t" --skill-dir "skills/$s" --only "$owned" --out "$OUT/$t"
  done
done
EOF
step "gen-loop" bash "$GEN_LOOP" "$COPY" "$GEN"
for t in omp opencode droid kilo agy; do
  log "      gen/$t: $(find "$GEN/$t" -name '*.md' 2>/dev/null | wc -l | tr -d ' ') md, $(find "$GEN/$t" -type f ! -name '*.md' 2>/dev/null | wc -l | tr -d ' ') other"
done

# --- c. temp-HOME install + check -------------------------------------------
H="$OUT/home"
mkdir -p "$H/.config/opencode" "$H/.factory" "$H/.config/kilo"
step "sync-install" env HOME="$H" bash "$COPY/tools/sync.sh"
step "sync-check"   env HOME="$H" bash "$COPY/tools/sync.sh" --check
# the install rewrote the kit-rules carriers / parity replicas / agy personas
# in the copy: they must still be byte-identical to the source repo's
if diff -rq --exclude .git --exclude __pycache__ --exclude spawns "$REPO" "$COPY" >"$OUT/step-post-install-drift.log" 2>&1; then
  PASS=$((PASS+1)); log "PASS  post-install-drift  (repo copy unchanged by install)"
else
  FAIL=$((FAIL+1)); log "FAIL  post-install-drift  exit=1 ($OUT/step-post-install-drift.log)"; tail -n 5 "$OUT/step-post-install-drift.log" | tee -a "$LOG"
fi

# --- d. read-only checks ----------------------------------------------------
step "drift-check"      python3 "$COPY/tools/drift-check.py"
step "kit-rules-check"  python3 "$COPY/tools/kit-rules.py" --check
step "parity-check"     python3 "$COPY/tools/parity.py" --check
step "manifest-check"   python3 "$COPY/tools/plugin-manifest.py" --check
step "evals-list"       python3 "$COPY/tools/evals.py" list
step "spec-design-check" python3 "$COPY/skills/spec-design/scripts/check.py" \
  "$COPY/skills/spec-design/examples/mini-spec/specs/mini-spec"

# --- e. summary --------------------------------------------------------------
log "elapsed: $((SECONDS - T0)) s"
log "SUMMARY  PASS=$PASS FAIL=$FAIL  out=$OUT"
[ "$FAIL" -eq 0 ]
