#!/usr/bin/env -S python3 -I
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

PLAN_DIR = ".claude"
PLAN_SUFFIX = ".md"
FILES_HEADING = "## Files"
SECTION_PREFIX = "## "
BASE_LINE = re.compile(r"^Base: `([^`]+)`$")
REMOTE = "origin"
STATE_FILE = "claude-check-gate.json"
STATE_VERSION = 2
FULL_ROUND_PATCH_FILE = "claude-check-gate-full.patch"
TEMP_INDEX_PREFIX = "claude-check-gate-index-"
MAX_BLOCKS = 3
UNCHECKED_MAX_LINES = 30
BELL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bell.sh")

PATCH_INDEX_PREFIX = "index "
HUNK_HEADER_PREFIX = "@@"

CODEX_MARKER = "codex-companion.mjs"
CODEX_CHECK = "codex"
AGY_MARKER = "agy -p"
AGY_CHECK = "agy"
REVIEW_PROMPTS = ("code-prompt.md", "business-prompt.md")
CROSS_REVIEW = "`~/.claude/skills/cross-review/SKILL.md`"
COMMAND_PREFIX = "<command-"
COMMAND_NAME = re.compile(r"<command-name>/([^<\s]+)</command-name>")
CHECKS = [
    ("simplify", "`/simplify`"),
    ("code-review", "`/code-review`"),
    ("security-review", "`/security-review`"),
    ("run", "`/run`"),
    (CODEX_CHECK, f"the cross review's Codex runs ({CROSS_REVIEW})"),
    (AGY_CHECK, f"the cross review's Antigravity runs ({CROSS_REVIEW})"),
]

ASYNC_LAUNCH_STATUSES = {"async_launched", "forked"}
STOPPED_TASK_PREFIX = "Successfully stopped task"
TASK_NOTIFICATION_ID = re.compile(r"<task-notification>.*?<task-id>([^<]+)</task-id>")

MSG_BLOCK = (
    "This branch's plan is in force and the code changed since the last check round, but these checks "
    "haven't run on it yet: {missing}. Run them as step 10 of the new-task skill describes, fix what they "
    "find, rerun the plan's Done commands, then stop."
)


def git(directory, *args, env=None):
    result = subprocess.run(["git", "-C", directory, *args], capture_output=True, text=True, check=True, env=env)
    return result.stdout.strip()


def has_files_section(plan_path):
    with open(plan_path, encoding="utf-8") as f:
        return FILES_HEADING in f.read().splitlines()


def plan_base(plan_path):
    with open(plan_path, encoding="utf-8") as f:
        for line in f.read().splitlines():
            if line.startswith(SECTION_PREFIX):
                return None
            match = BASE_LINE.match(line)
            if match:
                return match.group(1)
    return None


def merge_base(top, base):
    refs = []
    for ref in (base, f"{REMOTE}/{base}"):
        exists = subprocess.run(["git", "-C", top, "rev-parse", "-q", "--verify", ref + "^{commit}"], capture_output=True)
        if exists.returncode == 0:
            refs.append(ref)
    if not refs:
        return None
    try:
        return git(top, "merge-base", "HEAD", *refs)
    except subprocess.CalledProcessError:
        return None


def worktree_tree(top, git_dir, plan_rel):
    temp_index = os.path.join(git_dir, f"{TEMP_INDEX_PREFIX}{os.getpid()}")
    try:
        real_index = os.path.join(git_dir, "index")
        if os.path.exists(real_index):
            shutil.copyfile(real_index, temp_index)
        env = {**os.environ, "GIT_INDEX_FILE": temp_index}
        git(top, "rm", "--cached", "--ignore-unmatch", "-q", "--", plan_rel, env=env)
        git(top, "add", "-A", "--", ".", f":(exclude){plan_rel}", env=env)
        return git(top, "write-tree", env=env)
    finally:
        if os.path.exists(temp_index):
            os.remove(temp_index)


# Index lines and hunk headers (positions and function context) change whenever the base moves under an unchanged
# branch change, so a merge of the base must not count as new code.
def branch_patch(top, base_commit, tree):
    raw = git(top, "diff", "--binary", "--no-ext-diff", "--no-color", "-U0", base_commit, tree)
    lines = []
    for line in raw.splitlines():
        if line.startswith(PATCH_INDEX_PREFIX):
            continue
        lines.append(HUNK_HEADER_PREFIX if line.startswith(HUNK_HEADER_PREFIX) else line)
    return "\n".join(lines)


def changed_lines(old_patch, new_patch):
    matcher = difflib.SequenceMatcher(None, old_patch.splitlines(), new_patch.splitlines(), autojunk=False)
    return sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal")


def load_state(path):
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_state(path, **state):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f)


def read_text(path):
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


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
            elif block.get("name") == "Bash":
                command = tool_input.get("command") or ""
                if CODEX_MARKER in command:
                    found.add(CODEX_CHECK)
                elif AGY_MARKER in command and any(prompt in command for prompt in REVIEW_PROMPTS):
                    found.add(AGY_CHECK)
    return found


def recorded_checks(lines):
    found = set()
    for line in lines:
        try:
            found |= checks_in_line(line)
        except ValueError:
            continue
    return found


# Subagents, forked skills and background Codex and Antigravity runs report back through task notifications, so a
# stop while one is still out is a wait for its report, not the end of a round. Other background shells, such as dev
# servers, can outlive the round and don't count.
def background_work_pending(lines):
    reviewer_tool_uses = set()
    launched = set()
    finished = set()
    for line in lines:
        finished.update(TASK_NOTIFICATION_ID.findall(line))
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        content = (entry.get("message") or {}).get("content")
        if entry.get("type") == "assistant" and isinstance(content, list):
            for block in content:
                tool_input = block.get("input") or {}
                if (
                    block.get("type") == "tool_use"
                    and block.get("name") == "Bash"
                    and tool_input.get("run_in_background")
                    and any(marker in (tool_input.get("command") or "") for marker in (CODEX_MARKER, AGY_MARKER))
                ):
                    reviewer_tool_uses.add(block.get("id"))
        result = entry.get("toolUseResult")
        if entry.get("type") != "user" or not isinstance(result, dict):
            continue
        if result.get("agentId") and result.get("status") in ASYNC_LAUNCH_STATUSES:
            launched.add(result["agentId"])
        elif result.get("backgroundTaskId") and isinstance(content, list):
            if any(block.get("tool_use_id") in reviewer_tool_uses for block in content if isinstance(block, dict)):
                launched.add(result["backgroundTaskId"])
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
    if not os.path.isfile(plan_path) or not has_files_section(plan_path):
        return None

    git_dir = os.path.join(top, git(top, "rev-parse", "--git-dir"))
    state_path = os.path.join(git_dir, STATE_FILE)
    full_patch_path = os.path.join(git_dir, FULL_ROUND_PATCH_FILE)
    state = load_state(state_path)
    tree = worktree_tree(top, git_dir, plan_rel)
    base = plan_base(plan_path)
    base_commit = merge_base(top, base) if base else None
    patch = branch_patch(top, base_commit, tree) if base_commit else None
    current = hashlib.sha256(patch.encode()).hexdigest() if patch is not None else tree
    with open(data["transcript_path"], encoding="utf-8") as f:
        lines = f.read().splitlines()

    def allow(full_round):
        save_state(
            state_path,
            version=STATE_VERSION,
            fingerprint=current,
            session_id=data["session_id"],
            transcript_line=len(lines),
            blocks=0,
        )
        if full_round and patch is not None:
            write_text(full_patch_path, patch)
        return None

    if state is None:
        if not patch:
            return allow(full_round=patch is not None)
        state = {
            "version": STATE_VERSION,
            "fingerprint": None,
            "session_id": data["session_id"],
            "transcript_line": 0,
            "blocks": 0,
        }
    elif state.get("version") != STATE_VERSION:
        return allow(full_round=True)
    elif state["fingerprint"] == current:
        return allow(full_round=False)

    full_patch = read_text(full_patch_path)
    if patch is not None and full_patch is not None and changed_lines(full_patch, patch) < UNCHECKED_MAX_LINES:
        return allow(full_round=False)
    start = state["transcript_line"] if state["session_id"] == data["session_id"] else 0
    found = recorded_checks(lines[start:])
    missing = [label for check, label in CHECKS if check not in found]
    if not missing:
        return allow(full_round=True)
    if background_work_pending(lines):
        return None
    if state["blocks"] >= MAX_BLOCKS:
        return allow(full_round=False)
    save_state(state_path, **{**state, "blocks": state["blocks"] + 1})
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
