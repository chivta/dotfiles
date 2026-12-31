---
name: retro
description: Turn the corrections recorded from finished work into CLAUDE.md rules, or record a branch that has no PR.
argument-hint: "[branch]"
disable-model-invocation: true
---

# Retro

Argument: $ARGUMENTS

A daily job records what the user corrected in each merged PR, one file per PR in `~/.claude/retro/`. It covers PRs whose conversations are on this machine.

## With a branch

For work that never gets a PR. From its repo, run `~/.claude/skills/retro/scripts/retro.py <branch>` and show the record it wrote.

## Without an argument

Run `~/.claude/skills/retro/scripts/retro.py` to pick up PRs merged since the daily run, then read every record and `~/.claude/CLAUDE.md`. Group corrections that show the same preference, whatever words each record used.

Suggest a change for each group that spans three or more pieces of work; fewer can be a one-off. When `CLAUDE.md` already has a rule for it, the rule isn't working, so suggest sharper wording for that rule over a second one. When the group comes from a single repo and depends on its code, suggest it for that repo's `CLAUDE.md`.

Show each suggestion as the line to paste and the corrections behind it, then ask which to apply. The global `CLAUDE.md` lives in a public repo, so a suggested line names no employer, client, private repo or person.
