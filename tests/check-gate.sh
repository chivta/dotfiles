#!/bin/sh
set -eu

REPO=$(CDPATH='' cd "$(dirname "$0")/.." && pwd)
TMP=$(mktemp -d "${TMPDIR:-/tmp}/check-gate.XXXXXX")
trap 'rm -rf "$TMP"' EXIT HUP INT TERM
export GIT_CONFIG_GLOBAL=/dev/null GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
: > "$TMP/empty.jsonl"
for c in simplify code-review security-review run; do
  printf '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Skill","input":{"skill":"%s"}}]}}\n' "$c"
done > "$TMP/checked.jsonl"

# new_repo <name> <branch> <lines committed on it>
new_repo() {
  dir="$TMP/$1"
  git init -q -b main "$dir"
  git -C "$dir" commit -q --allow-empty -m base
  [ "$2" = main ] || git -C "$dir" switch -q -c "$2"
  seq "$3" > "$dir/code.go"
  git -C "$dir" add code.go
  git -C "$dir" commit -q -m work
}

# expect <block|allow> <transcript> <what>
expect() {
  out=$(printf '{"cwd":"%s","session_id":"s","transcript_path":"%s"}' "$dir" "$TMP/$2" | "$REPO/claude/hooks/check-gate.py")
  case "$out" in *'"decision": "block"'*) got=block ;; *) got=allow ;; esac
  [ "$got" = "$1" ] || { echo "failed: $3: expected $1, got $got" >&2; exit 1; }
}

new_repo plain feature 150
expect allow empty.jsonl "repo not opted in"

new_repo planned feature 5
mkdir "$dir/.claude"
printf '## Files\n' > "$dir/.claude/feature.md"
expect block empty.jsonl "planned branch, small first implementation"
new_repo planned-checked feature 5
mkdir "$dir/.claude"
printf '## Files\n' > "$dir/.claude/feature.md"
expect allow checked.jsonl "planned branch after the checks"

new_repo opted feature 150
git -C "$dir" config claude.checkGate true
git -C "$dir" worktree add -q -b other "$TMP/opted-wt" main
expect block empty.jsonl "opted-in feature branch"
dir="$TMP/opted-wt"
seq 150 > "$dir/code.go"
git -C "$dir" add code.go
git -C "$dir" commit -q -m work
expect block empty.jsonl "worktree of an opted-in repo"

new_repo opted-checked feature 150
git -C "$dir" config claude.checkGate true
expect allow checked.jsonl "opted-in branch after the checks"

new_repo small feature 50
git -C "$dir" config claude.checkGate true
expect allow empty.jsonl "opted-in branch, small change"

new_repo default main 150
git -C "$dir" config claude.checkGate true
expect allow empty.jsonl "default branch"

echo 'passed: check gate follows plans and the per-repo setting'
