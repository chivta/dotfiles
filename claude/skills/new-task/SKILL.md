---
name: new-task
description: Start a development task in any project from tracker tasks or a description: branch it from its fresh base, explain it, plan the scope, then implement, trim and check against that plan.
argument-hint: "[-r|-y] <task keys, URLs or description>"
disable-model-invocation: true
---

# New task

Task: $ARGUMENTS. It is tracker task keys or URLs (Jira, Kaneo or another tracker), a description in the user's words, or both, and together they are one task: one project, one branch. A leading `-r` or `-y` is the plan-approval flag step 7 reads, not part of the task.

## 1. Read the task

Fetch each tracker task with that tracker's tools in this session, such as the Atlassian tools for Jira or the Kaneo tools for Kaneo, comments included, and read the pages the task or the description links, since requirements often change there. When the session has no tools for a tracker, stop and say which tools are missing, because a task guessed from its key plans the wrong scope. From here on, "the task" means the tracker tasks with their comments and the description, as written.

## 2. Find the project

The project is the git repo the session is in, unless the task names another. Outside any repo, it's the git repo directly under `~/Projects` whose README and CLAUDE.md match the task; ask with AskUserQuestion when more than one stays plausible.

## 3. Branch from the fresh base

The base is `stage` when origin has it, otherwise origin's default branch; in a repo without origin, it's the branch checked out now. Branch name: a 2–4 word English slug of the task, after the tracker task keys when there are any, e.g. `retry-failed-uploads` or `PROJ-101-PROJ-102-video-retries`; the cross review reads the keys back from it.

**Worktree container**, where the project root is a bare repo (`git -C <root> rev-parse --is-bare-repository` prints `true`):

1. Update local `<base>`. If a worktree has it checked out (`git -C <root> worktree list`), run `git -C <that worktree> pull --ff-only`; otherwise `git -C <root> fetch origin <base>:<base>`.
2. `git -C <root> worktree add -b <branch> <root>/<dir> <base>`. `<dir>` names what the task is about in 1–3 kebab-case words with no task key, like `grok-video` or `upload-gdrive`, and must not exist yet.

**Plain checkout**, any other repo:

1. If `git status --porcelain` prints anything, stop and ask; the uncommitted work is the user's.
2. `git switch <base> && git pull --ff-only && git switch -c <branch>`, without the pull when there's no origin.

## 4. Name the session

The session name becomes the kitty tab title, so it has to be readable in a narrow tab: one lowercase word for the task, like `drive` for `upload-gdrive` or `grok` for `grok-video`. Write it with `printf %s <name> > "$TMPDIR/claude-session-title-$CLAUDE_CODE_SESSION_ID"`. Only a hook can rename a session, and `~/.claude/hooks/session-title.sh` applies the name on the user's next prompt.

## 5. Enter the directory

`cd` into the new worktree or repo with Bash. The shell keeps that directory only when it's inside the session's working directories, so use absolute paths for the rest of the run. The built-in `/cd` is user-only; the closing message hands it to the user to move the whole session.

## 6. Explain

Explain the task, reading the code in the new directory. Answer in chat.

## 7. Plan the scope

Write the plan to `.claude/<branch>.md` in the new directory. It is the scope fixed before any code exists, so it holds only what the task asks for. It's a local file and stays out of every commit.

````markdown
# <task summary>

Base: `<the base from step 3>`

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

With tracker tasks, the title starts with their keys and each requirement quotes its task, or the later comment that changed it, after that task's key: `1. PROJ-101: "<quote>"`. Each test fails before the change and passes after it; where the area has no tests, name the command whose output shows the behaviour. Files lists every file the change touches, tests included. `~/.claude/hooks/check-gate.py` reads the Base line.

After the explanation, paste the whole plan into the chat and decide whether to stop. With `-r`, stop; with `-y`, go on; with neither, stop only when an open question is left, a place where the plan rests on an assumption that neither the task, the pages it links nor the code settles. To stop, list the open questions with the assumption the plan makes for each, ask the user to approve or change the plan, and give the branch and the directory. To go on, give the branch and the directory and continue with step 8 in the same turn.

When the new directory isn't the session's own, the message that hands control back to the user, the plan approval or else the final report, tells them to run the command below themselves to move the session there, and prints it last in its own code block so it copies cleanly:

```
/cd <absolute path of the new directory>
```

## 8. Implement

Once the plan is settled, approved by the user or passed through step 7 without a stop, write its tests first and run them to see them fail, then write the code that makes them pass. Building is done when every command under Done passes: show the commands with their output and write no more code for the plan.

When a requirement turns out to need a file outside Files, add the file there with the requirement it serves. A file no requirement needs stays untouched, however much it invites improvement.

## 9. Trim

Once Done passes, give a fresh-context subagent the plan and the change: `git diff $(git merge-base <base> HEAD)` plus untracked files other than the plan, where `<base>` is the plan's Base. It maps every hunk to the requirement it serves, deletes the hunks that serve none, and reports hunks that break a requirement, quoting it. Fix those, adding code only where a quoted requirement asks for it, then rerun Done. Repeat on what changed since the previous round, three rounds at most; whatever the third round still deletes or reports goes into the final report.

## 10. Check

After the trim, run five checks on the branch in this order, fixing what each one finds before starting the next:

1. the `simplify` skill;
2. the `code-review` skill with `high --fix`;
3. the `security-review` skill;
4. the cross review: follow `~/.claude/skills/cross-review/SKILL.md` with the task's keys, URLs and description as its arguments and the plan's Base as the base branch. That skill leaves fixes to the user; here you fix its findings yourself;
5. the `run` skill, to see the change working.

Fix every finding that holds. A finding that asks for behaviour no requirement in the plan names goes into the final report instead of the code, and so does each finding you dismiss, with the reason. Then rerun Done. `~/.claude/hooks/check-gate.py` blocks the hand-back until all five have run in this round.

The final report is where the user's attention comes back, so it carries everything they need to decide on: what each check found and what was fixed, the dismissed findings, what the trim left open, the cross review's open questions, and the plan cross-check's log tail when it failed.
