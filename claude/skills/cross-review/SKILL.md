---
name: cross-review
description: Review the branch diff against its parent branch with Codex gpt-6.1-sol and Antigravity gemini-4-neon-xhigh in parallel, each reviewing code quality and business correctness against the Jira tickets.
argument-hint: "[JIRA-KEY...] [base-branch]"
disable-model-invocation: true
---

# Cross review

Arguments: $ARGUMENTS. Jira keys and a base branch, both optional.

Codex and Antigravity each run the same two reviews of the same diff, four runs in parallel. They are different model families with different blind spots, so a finding both raise is the strongest signal this review gives, and a finding only one raises is a lead to verify. The code review never sees the tickets, so it judges the code on its own terms. The business review gets the whole ticket context in its prompt, because the reviewers know only what the prompt carries.

## 1. Pin the diff

Run `git fetch origin`, then pick the base branch: the one in the arguments, else the open PR's base (`gh pr view --json baseRefName -q .baseRefName`), else the closest long-lived branch:

```
for b in stage develop main master; do git rev-parse -q --verify origin/$b >/dev/null && echo "$(git rev-list --count origin/$b..HEAD) $b"; done | sort -n | head -1
```

`SHA=$(git merge-base origin/<BASE> HEAD)`. The review covers `git diff $SHA` (commits plus uncommitted changes) and untracked files. If both are empty, stop and say so.

## 2. Pack the ticket context

Keys come from the arguments, else from the branch name (`PROJ-101-PROJ-102-video-retries` holds two). With no key, ask the user; if there is no ticket, run only the code review and say the business review was skipped.

Fetch with the Atlassian tools, `view: "evidence"`, and collect:

- each ticket: summary, type, status, description, acceptance criteria, every text custom field, and all comments (`listJiraIssueComments`);
- its parent epic, subtasks and every linked issue, with the same fields and comments;
- Confluence pages linked from any of them (`getConfluenceContent`);
- links you can't fetch (Figma, Google Docs, Loom) as URLs with the sentence around them.

Stop one hop from the tickets: links of linked issues aren't followed. Paste everything verbatim, comments in chronological order with author and date, because later comments often change the requirements and a summary drops the details this review exists to check.

## 3. Run the reviews

In a new directory under the scratchpad, write `code-prompt.md` and `business-prompt.md` from the templates below, filling `<BASE>`, `<SHA>` and the context. Start all four runs from the repo root, each in its own Bash call with `run_in_background: true`. Each takes several minutes and you are notified when it exits. stdout holds only the reviewer's final message and stderr its progress; on a non-zero exit or an empty stdout file, report the tail of the log instead of that review.

Codex runs go through the Codex plugin's companion runtime, which tracks them as jobs visible in `/codex:status` and `/codex:result`. Without `--write` a task runs in a read-only sandbox. If the companion reports Codex missing or unauthenticated, tell the user to run `/codex:setup`.

```
companion=$(ls -d ~/.claude/plugins/cache/openai-codex/codex/*/scripts/codex-companion.mjs | sort -V | tail -1)
node "$companion" task --model gpt-6.1-sol --effort high --prompt-file <dir>/code-prompt.md > <dir>/codex-code.md 2> <dir>/codex-code.log
```

Antigravity runs go through `agy -p`, whose headless mode denies every file write because it can't ask for permission, so the run stays read-only. If it reports a missing login, tell the user to run `agy` once interactively to sign in.

```
agy -p "$(cat <dir>/code-prompt.md)" --model gemini-4-neon-xhigh > <dir>/agy-code.md 2> <dir>/agy-code.log
```

Run each command once more with `business` in place of `code`.

`code-prompt.md`:

```xml
<task>
Review `git diff <SHA>` (this branch's changes since it left <BASE>, uncommitted ones included) and the untracked files in `git status --short`. Read the surrounding code as needed.
Judge the code alone, as if you knew nothing about why it was written: readability and style, simplifications, duplication of existing helpers, wasted work and resources, and inconsistency with how the rest of the codebase does the same thing (naming, layout, error handling, libraries, tests). The repo's CLAUDE.md and AGENTS.md files and the "Project conventions" and "Comments" sections of ~/.claude/CLAUDE.md are the house rules.
Whether the change does the right thing for the product is out of scope; a separate review covers it.
</task>

<grounding_rules>
Cite the path:line in the diff for every finding, and the existing code it is inconsistent with when there is one. Label inferences as inferences.
</grounding_rules>

<structured_output_contract>
Findings ordered by impact, each as: `path:line` — the problem — the concrete change. No praise and no summary of the diff. If nothing is worth changing, say so in one line.
</structured_output_contract>
```

`business-prompt.md`:

```xml
<task>
Review `git diff <SHA>` (this branch's changes since it left <BASE>, uncommitted ones included) and the untracked files in `git status --short` against the business context below. Read the surrounding code to trace how data actually flows.
Check whether the change does what the tickets ask: requirements missing or partly implemented, requirements misread, behaviour that contradicts a comment, the epic or a linked ticket, and edge cases the context names or implies that the code mishandles. Where a later comment disagrees with the description, the comment wins.
Then check the opposite direction: every business behaviour the diff adds that no requirement asks for, such as an extra feature, option, status, field, endpoint, fallback, setting, or handling of a case the context never mentions. Mark each one unnecessary, because only what the tickets ask for ships: every extra is code to maintain and behaviour nobody signed off on. Code a requirement can't be built without (plumbing, the refactors it forces, tests) is not a feature and stays off this list.
Last, suggest lines the author can add to their task prompts or CLAUDE.md so the coding agent stops adding such extras. Read ~/.claude/CLAUDE.md and the repo's CLAUDE.md and AGENTS.md first; where a rule there already forbids an extra, quote it and suggest sharper wording that would have caught this case.
Code style is out of scope; a separate review covers it.
</task>

<business_context>
<the packed ticket context, verbatim>
</business_context>

<grounding_rules>
Cite for every finding the requirement (ticket key and a quote) and the path:line that breaks or misses it. Label inferences and open questions as such.
</grounding_rules>

<structured_output_contract>
1. Requirements checklist: each requirement from the context, marked done, partial or missing, with path:line; then each business behaviour no requirement asks for, marked unnecessary, with path:line and what it adds.
2. Findings ordered by severity, each as: requirement — `path:line` — what is wrong — the concrete change.
3. Questions the context leaves open for the ticket author.
4. Prompt additions: each suggested line ready to paste, with the unnecessary items it would have prevented. Omit the section when nothing is unnecessary.
No summary of the diff.
</structured_output_contract>
```

## 4. Report

Merge each section's two reviews: a finding both reviewers raise about the same `path:line` and problem is one finding marked `both`; every other finding is marked `codex` or `agy`. Either reviewer is sometimes wrong, so open each single-reviewer finding's path:line and drop the ones that don't hold. Report two sections, Code and Business, `both` findings first, then the rest, most severe first within each group, each finding with its `path:line` and mark; from the business checklists keep only partial, missing and unnecessary items, and pass the open questions and prompt additions of both reviewers on, merging duplicates. Leave the code unchanged; the user picks what to fix.
