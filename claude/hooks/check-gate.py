#!/usr/bin/env -S python3 -I
import json
import os
import re
import subprocess
import sys

PLAN_DIR = ".claude"
PLAN_SUFFIX = ".md"
FILES_HEADING = "## Files"
STATE_FILE = "claude-check-gate.json"
STATE_VERSION = 5
INITIAL_IMPLEMENTATION_LINES = 1
DEVELOPMENT_LINES = 100
OPT_IN_ENV = "CLAUDE_CHECK_GATE"
LONG_LIVED_BRANCHES = ("main", "master", "stage", "develop")
NON_CODE_EXTENSIONS = ("json", "md", "yaml", "yml", "txt", "toml", "ini", "csv", "xml", "lock", "sum")
BELL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bell.sh")

GIT_STEPS = ("rebase", "merge", "pull", "commit (merge)", "cherry-pick", "commit (cherry-pick)", "revert")
RESET_STEP = "reset"
BINARY_COUNT = "-"

INTERRUPT_PREFIX = "[Request interrupted by user"

COMMAND_PREFIX = "<command-"
COMMAND_NAME = re.compile(r"<command-name>/([^<\s]+)</command-name>")
CHECKS = [
    ("simplify", "`/simplify`"),
    ("code-review", "`/code-review`"),
    ("security-review", "`/security-review`"),
    ("run", "`/run`"),
]

ASYNC_LAUNCH_STATUSES = {"async_launched", "forked"}
STOPPED_TASK_PREFIX = "Successfully stopped task"
TASK_NOTIFICATION_ID = re.compile(r"<task-notification>.*?<task-id>([^<]+)</task-id>")

MSG_BLOCK = (
    "This branch got real development, but these checks haven't run on it yet: {missing}. Run them as step 10 of "
    "~/.claude/skills/new-task/SKILL.md describes, fix what they find, rerun the plan's Done commands, or the "
    "repo's tests and linter when the branch has no plan, then stop."
)


def git(directory, *args, env=None):
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True, check=True, env=env)
    return result.stdout.strip()


def has_files_section(plan_path):
    with open(plan_path, encoding="utf-8") as f:
        return FILES_HEADING in f.read().splitlines()


# A repo opts in through "env" in its .claude/settings.json, which Claude Code passes on to hooks.
def opted_in(branch):
    return os.environ.get(OPT_IN_ENV) == "1" and branch not in LONG_LIVED_BRANCHES


def lines_between(top, old, new):
    non_code = [f":(exclude)*.{extension}" for extension in NON_CODE_EXTENSIONS]
    total = 0
    for row in git(top, "diff", "--numstat", old, new, "--", ".", *non_code).splitlines():
        added, deleted, _ = row.split("\t", 2)
        if added != BINARY_COUNT:
            total += max(int(added), int(deleted))
    return total


# Git commands such as rebases, merges and cherry-picks move existing code, so only the stretches of the branch's
# reflog between them count as written here.
def lines_outside(git_steps, top, branch, checked_head):
    steps = []
    for entry in git(top, "log", "-g", "--format=%H %gs", f"refs/heads/{branch}").splitlines():
        commit, _, action = entry.partition(" ")
        steps.append((commit, action))
        if commit == checked_head:
            break
    steps.reverse()
    total = 0
    start = previous = steps[0][0]
    for commit, action in steps[1:]:
        if action.startswith(git_steps):
            total += lines_between(top, start, previous)
            start = commit
        previous = commit
    return total + lines_between(top, start, previous)


# A reset that drops commits writes nothing, and neither does a soft reset that squashes them into a new commit. The
# first is only visible when the reset is skipped, the second only when it isn't, so the smaller count is the real one.
def written_lines(top, branch, checked_head):
    return min(
        lines_outside(GIT_STEPS, top, branch, checked_head),
        lines_outside((*GIT_STEPS, RESET_STEP), top, branch, checked_head),
    )


def load_state(path):
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_state(path, **state):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f)


def skill_check(name):
    return name.rsplit(":", 1)[-1]


def message_text(content):
    if isinstance(content, str):
        return content
    return "".join(block.get("text", "") for block in content if block.get("type") == "text")


def checks_in_line(line):
    entry = json.loads(line)
    message = entry.get("message") or {}
    content = message.get("content")
    found = set()
    if entry.get("type") == "user" and content:
        text = message_text(content).lstrip()
        match = COMMAND_NAME.search(text)
        if text.startswith(COMMAND_PREFIX) and match:
            found.add(skill_check(match.group(1)))
    elif entry.get("type") == "assistant" and isinstance(content, list):
        for block in content:
            if block.get("type") != "tool_use":
                continue
            tool_input = block.get("input") or {}
            if block.get("name") == "Skill":
                found.add(skill_check(tool_input.get("skill") or ""))
    return found


def recorded_checks(lines):
    found = set()
    for line in lines:
        try:
            found |= checks_in_line(line)
        except ValueError:
            continue
    return found


def interrupted(lines):
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        content = (entry.get("message") or {}).get("content")
        if entry.get("type") == "user" and content and message_text(content).startswith(INTERRUPT_PREFIX):
            return True
    return False


# Subagents and forked skills report back through task notifications, so a stop while one is still out is a wait
# for its report, not the end of a round. Background shells, such as dev servers, can outlive the round and don't
# count.
def background_work_pending(lines):
    launched = set()
    finished = set()
    for line in lines:
        finished.update(TASK_NOTIFICATION_ID.findall(line))
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        result = entry.get("toolUseResult")
        if entry.get("type") != "user" or not isinstance(result, dict):
            continue
        if result.get("agentId") and result.get("status") in ASYNC_LAUNCH_STATUSES:
            launched.add(result["agentId"])
        elif result.get("task_id") and str(result.get("message", "")).startswith(STOPPED_TASK_PREFIX):
            finished.add(result["task_id"])
    return bool(launched - finished)


def handle(data):
    top = git(data["cwd"], "rev-parse", "--show-toplevel")
    branch = git(top, "branch", "--show-current")
    if not branch:
        return None
    plan_rel = os.path.join(PLAN_DIR, branch + PLAN_SUFFIX)
    plan_path = os.path.join(top, plan_rel)
    planned = os.path.isfile(plan_path) and has_files_section(plan_path)
    if not planned and not opted_in(branch):
        return None

    state_path = os.path.join(top, git(top, "rev-parse", "--git-dir"), STATE_FILE)
    state = load_state(state_path)
    head = git(top, "rev-parse", "HEAD")
    with open(data["transcript_path"], encoding="utf-8") as f:
        lines = f.read().splitlines()

    def allow(checked_head):
        save_state(
            state_path,
            version=STATE_VERSION,
            checked_head=checked_head,
            session_id=data["session_id"],
            transcript_line=len(lines),
            block=None,
        )

    if state is None:
        state = {
            "version": STATE_VERSION,
            "checked_head": None,
            "session_id": data["session_id"],
            "transcript_line": 0,
            "block": None,
        }
    elif state["version"] != STATE_VERSION:
        return allow(head)

    checked_head = state["checked_head"]
    written = written_lines(top, branch, checked_head)
    initial = planned and not checked_head
    if written < (INITIAL_IMPLEMENTATION_LINES if initial else DEVELOPMENT_LINES):
        return allow(head if checked_head else None)
    same_session = state["session_id"] == data["session_id"]
    found = recorded_checks(lines[state["transcript_line"] if same_session else 0:])
    missing = [label for check, label in CHECKS if check not in found]
    if not missing:
        return allow(head)
    if background_work_pending(lines):
        return None
    block = state["block"]
    if block and same_session:
        if interrupted(lines[block["transcript_line"]:]):
            return allow(head)
        if len(missing) >= block["missing"] and written - block["written"] < DEVELOPMENT_LINES:
            block["written"] = written
            save_state(state_path, **state)
            return None
    state["block"] = {"transcript_line": len(lines), "missing": len(missing), "written": written}
    save_state(state_path, **state)
    return {"decision": "block", "reason": MSG_BLOCK.format(missing=", ".join(missing))}


def main():
    try:
        out = handle(json.load(sys.stdin))
    except Exception:
        out = None
    if out:
        print(json.dumps(out))
    else:
        subprocess.run([BELL])


main()
