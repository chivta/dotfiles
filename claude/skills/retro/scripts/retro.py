#!/usr/bin/env -S python3 -I
import argparse
import concurrent.futures
import datetime
import json
import os
import re
import subprocess
import sys

CLAUDE_HOME = os.path.expanduser("~/.claude")
TRANSCRIPTS = os.path.join(CLAUDE_HOME, "projects")
RECORDS = os.path.join(CLAUDE_HOME, "retro")
PROMPT = os.path.join(os.path.dirname(os.path.realpath(__file__)), "record-prompt.md")
# Timers start with a bare PATH; these hold claude and gh on Linux and macOS.
TOOL_DIRS = [os.path.expanduser("~/.local/bin"), "/opt/homebrew/bin", "/usr/local/bin"]

MERGED_WITHIN_DAYS = 14
MAX_MERGED = 1000
GITHUB_WORKERS = 8
MODEL = "sonnet"
EFFORT = "high"
CLAUDE_TIMEOUT_SECONDS = 900
USER_TEXT_CHARS = 6000
ASSISTANT_TEXT_CHARS = 1500
EDIT_CHARS = 700
MAX_INPUT_CHARS = 500_000

SYSTEM_REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
HARNESS_PREFIXES = (
    "<task-notification>", "<agent-message", "<local-command", "<command-", "Caveat:",
    "This session is being continued from a previous conversation",
)


def run(*args, stdin=None, timeout=None):
    result = subprocess.run(args, input=stdin, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"{args[0]} exited {result.returncode}: {(result.stderr or result.stdout).strip()[-500:]}")
    return result.stdout.strip()


def clip(text, limit):
    return text if len(text) <= limit else text[:limit] + " [cut]"


def merged_prs():
    since = datetime.date.today() - datetime.timedelta(days=MERGED_WITHIN_DAYS)
    found = json.loads(run(
        "gh", "search", "prs", "--author=@me", "--merged", f"--merged-at=>={since}",
        "--limit", str(MAX_MERGED), "--json", "number,repository",
    ))
    return [(pr["repository"]["nameWithOwner"], pr["number"]) for pr in found]


def record_path(repo, name):
    return os.path.join(RECORDS, f"{repo}-{name}.md".replace("/", "-"))


def transcripts():
    for project in os.scandir(TRANSCRIPTS):
        if project.is_dir():
            for file in os.scandir(project.path):
                if file.name.endswith(".jsonl"):
                    yield file.path


def attach_transcripts(works):
    for work in works:
        work["transcripts"] = []
        work["needles"] = [f'"gitBranch":{json.dumps(work["branch"])}'.encode(), work["repo"].encode()]
    for path in transcripts():
        with open(path, "rb") as f:
            content = f.read()
        for work in works:
            if all(needle in content for needle in work["needles"]):
                work["transcripts"].append(path)
    for work in works:
        work["transcripts"].sort(key=os.path.getmtime)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(block.get("text", "") for block in content if block.get("type") == "text")


def edit_of(block):
    tool_input = block.get("input") or {}
    if block.get("name") == "Edit":
        return f"{tool_input.get('file_path')}\n--- old\n{clip(tool_input.get('old_string', ''), EDIT_CHARS)}\n+++ new\n{clip(tool_input.get('new_string', ''), EDIT_CHARS)}"
    if block.get("name") == "Write":
        return f"{tool_input.get('file_path')}\n+++ written\n{clip(tool_input.get('content', ''), EDIT_CHARS)}"
    return None


def conversation(path):
    parts = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("isMeta") or entry.get("isSidechain"):
                continue
            stamp = entry.get("timestamp", "")
            content = (entry.get("message") or {}).get("content") or []
            attachment = entry.get("attachment") or {}
            if entry.get("type") == "user" or attachment.get("type") == "queued_command":
                raw = text_of(attachment.get("prompt") or content)
                text = SYSTEM_REMINDER.sub("", raw).strip()
                if text and not text.startswith(HARNESS_PREFIXES):
                    parts.append(f"[{stamp}] USER: {clip(text, USER_TEXT_CHARS)}")
            elif entry.get("type") == "assistant":
                text = text_of(content).strip()
                if text:
                    parts.append(f"[{stamp}] CLAUDE: {clip(text, ASSISTANT_TEXT_CHARS)}")
                for block in content:
                    edit = edit_of(block) if isinstance(block, dict) else None
                    if edit:
                        parts.append(f"[{stamp}] CLAUDE EDITED: {edit}")
    return "\n\n".join(parts)


def pr_details(repo, number):
    fields = "title,url,headRefName,mergedAt,commits,reviews,comments"
    pr = json.loads(run("gh", "pr", "view", str(number), "-R", repo, "--json", fields))
    return {
        "repo": repo,
        "name": str(number),
        "number": number,
        "branch": pr["headRefName"],
        "heading": f"{pr['title']}\n\n{pr['url']}, merged {pr['mergedAt']}",
        "commits": [f"[{c['authoredDate']}] {c['messageHeadline']}" for c in pr["commits"]],
        "review": [
            f"[{c.get('submittedAt') or c.get('createdAt')}] {(c.get('author') or {}).get('login')}: {c['body']}"
            for c in pr["reviews"] + pr["comments"] if c["body"]
        ],
    }


def inline_comments(repo, number):
    lines = run(
        "gh", "api", "--paginate", f"repos/{repo}/pulls/{number}/comments",
        "--jq", '.[] | "[\\(.created_at)] \\(.user.login) on \\(.path):\\n\\(.diff_hunk)\\n> \\(.body)\\n"',
    )
    return [lines] if lines else []


def branch_work(branch):
    top = run("git", "rev-parse", "--show-toplevel")
    return {
        "repo": top,
        "name": branch,
        "branch": branch,
        "heading": f"{branch} in {os.path.basename(top)}",
        "commits": run("git", "log", "-50", "--format=[%aI] %s", branch).splitlines(),
        "review": [],
    }


def record(work, path):
    if "number" in work:
        work["review"] += inline_comments(work["repo"], work["number"])
    sections = [
        ("work", [work["heading"]]),
        ("commits", work["commits"]),
        ("review", work["review"]),
        ("conversations", [conversation(p) for p in work["transcripts"]]),
    ]
    text = "\n\n".join(f"<{tag}>\n" + "\n\n".join(body) + f"\n</{tag}>" for tag, body in sections if body)
    if len(text) > MAX_INPUT_CHARS:
        print(f"{work['name']}: input cut from {len(text)} to its last {MAX_INPUT_CHARS} characters", file=sys.stderr)
        text = text[-MAX_INPUT_CHARS:]
    # The input holds other people's comments, so the model gets no tools and only its text is saved.
    result = run(
        "claude", "-p", "--tools", "", "--setting-sources", "", "--no-session-persistence",
        "--model", MODEL, "--effort", EFFORT, "--system-prompt-file", PROMPT,
        stdin=text, timeout=CLAUDE_TIMEOUT_SECONDS,
    )
    os.makedirs(RECORDS, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {work['heading']}\n\n{result}\n")


def main():
    parser = argparse.ArgumentParser(description="Record what the user corrected in finished work.")
    parser.add_argument("branch", nargs="?", help="branch of the current repo; without it, every newly merged PR")
    parser.add_argument("--dry-run", action="store_true", help="list the work and its transcripts, call no model")
    args = parser.parse_args()
    os.environ["PATH"] = os.pathsep.join([*TOOL_DIRS, os.environ.get("PATH", "")])

    if args.branch:
        works = [branch_work(args.branch)]
    else:
        new = [(repo, number) for repo, number in merged_prs() if not os.path.exists(record_path(repo, number))]
        with concurrent.futures.ThreadPoolExecutor(GITHUB_WORKERS) as pool:
            works = list(pool.map(lambda pr: pr_details(*pr), new))
    attach_transcripts(works)

    failed = False
    for work in works:
        path = record_path(os.path.basename(work["repo"]) if args.branch else work["repo"], work["name"])
        label = f"{work['repo']} {work['name']}"
        if not work["transcripts"]:
            print(f"{label}: no conversation on this machine")
            continue
        if args.dry_run:
            print(f"{label}: {len(work['transcripts'])} conversations -> {path}")
            continue
        try:
            record(work, path)
            print(f"{label}: {path}", flush=True)
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            failed = True
            print(f"{label}: {error}", file=sys.stderr, flush=True)
    sys.exit(failed)


main()
