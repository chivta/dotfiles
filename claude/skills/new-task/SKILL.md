---
name: new-task
description: Start a development task from the final state the user wants: explain how it maps to the code, wait for approval, then implement, trim and check against it.
argument-hint: "<desired state, task keys or URLs>"
disable-model-invocation: true
---

# New task

Task: $ARGUMENTS. It is the final state the user wants to see, in their own words, tracker task keys or URLs (Jira, Kaneo or another tracker), or both, and together they are one task on one branch. The session is already in the directory the work belongs in.

## 1. Read the task

Fetch each tracker task with that tracker's tools in this session, such as the Atlassian tools for Jira or the Kaneo tools for Kaneo, comments included, and read the pages the task or the description links, since requirements often change there. When the session has no tools for a tracker, stop and say which tools are missing, because a task guessed from its key plans the wrong scope. From here on, "the task" means the tracker tasks with their comments and the description, as written.

## 2. Branch from the fresh base

The base is `stage` when origin has it, otherwise origin's default branch; in a repo without origin, it's the branch checked out now. Branch name: a 2–4 word English slug of the task, after the tracker task keys when there are any, e.g. `retry-failed-uploads` or `PROJ-101-PROJ-102-video-retries`; the cross review reads the keys back from it.

**A linked worktree the session already runs in** (`git rev-parse --git-dir` and `--git-common-dir` differ), on a branch with no commits past the base: stay in it. Run `git fetch origin && git rebase origin/<base>` and keep the branch, because whatever created the worktree, such as T3 Code, tracks it by that name.

**Any other checkout**:

1. If `git status --porcelain` prints anything, stop and ask; the uncommitted work is the user's.
2. `git switch <base> && git pull --ff-only && git switch -c <branch>`, without the pull when there's no origin.

## 3. Name the session

The session name becomes the kitty tab title, so it has to be readable in a narrow tab: one lowercase word for the task, like `drive` for `upload-gdrive` or `grok` for `grok-video`. Write it with `printf %s <name> > "$TMPDIR/claude-session-title-$CLAUDE_CODE_SESSION_ID"`. Only a hook can rename a session, and `~/.claude/hooks/session-title.sh` applies the name on the user's next prompt.

## 4. Explain the mapping

The user has described the final state in human terms; the code is the other side. Read the code and explain how that state maps to it: what each part of what they described turns into in this codebase. The user reads it to see whether you understood their vision before any code exists.

Ask whatever the task and the code leave open, ask the user to approve the mapping or correct it, and stop. No code is written before they approve; when they correct it, explain what changed and ask again.

## 5. Write the plan

Once the user approves, write the approved mapping as a plan to `.claude/<branch>.md` and go on without asking again. It is the scope the trim and the checks measure the change against, so it holds only what the task asks for. It's a local file and stays out of every commit.

````markdown
# <task summary>

Base: `<the base from step 2>`

## Requirements

1. "<requirement quoted from the task or a page it links>"

## Tests

- R1: `<test file>` `<test name>`: <what it asserts>

## Done

```sh
<test, build and lint commands for this repo>
```

## Files

- `<path from the repo root>` — R1
````

With tracker tasks, the title starts with their keys and each requirement quotes its task, or the later comment that changed it, after that task's key: `1. PROJ-101: "<quote>"`. Each test fails before the change and passes after it; where the area has no tests, name the command whose output shows the behaviour. Files lists every file the change touches, tests included.

## 6. Implement

Write the plan's tests first and run them to see them fail, then write the code that makes them pass. Building is done when every command under Done passes: show the commands with their output and write no more code for the plan.

When a requirement turns out to need a file outside Files, add the file there with the requirement it serves. A file no requirement needs stays untouched, however much it invites improvement.

## 7. Trim

Once Done passes, give a fresh-context subagent the plan and the change: `git diff $(git merge-base <base> HEAD)` plus untracked files other than the plan, where `<base>` is the plan's Base. It maps every hunk to the requirement it serves, deletes the hunks that serve none, and reports hunks that break a requirement, quoting it. Fix those, adding code only where a quoted requirement asks for it, then rerun Done. Repeat on what changed since the previous round, three rounds at most; whatever the third round still deletes or reports goes into the final report.

## 8. Check

After the trim, run four checks on the branch in this order, fixing what each one finds before starting the next:

1. the `simplify` skill;
2. the `code-review` skill with `high --fix`;
3. the `security-review` skill;
4. the `run` skill, to see the change working.

Fix every finding that holds. A finding that asks for behaviour no requirement in the plan names goes into the final report instead of the code, and so does each finding you dismiss, with the reason. Then rerun Done. `~/.claude/hooks/check-gate.py` blocks the hand-back while any of the four is missing: after the initial implementation, then after any turn that writes 100 or more lines, such as a new feature or a refactoring. Smaller fixes and git commands don't trigger a round, and the user interrupting one waives it.

The final report is where the user's attention comes back, so it carries everything they need to decide on: what each check found and what was fixed, the dismissed findings, and what the trim left open.
