---
name: unaddressed
description: Find work I forgot: Jira tickets left in the wrong column, PR reviews I owe, review feedback on my PRs, blocked PRs and unanswered Jira comments.
disable-model-invocation: true
---

# Unaddressed

List what waits on me, with the action each item needs. This is a report: moving tickets, reviewing and replying stay with me. Jira is the site `cloudId: "https://amomobile.atlassian.net"`, where my accountId is `712020:3bf1521b-272e-41bb-b5a0-f793bffae82d`. Run the script and both Jira searches in parallel.

## 1. GitHub

`python3 "<this skill's folder>/scripts/prs.py"` prints, for open `amomama` PRs: review requests to me; PRs I reviewed that got new commits or replies in my threads since; feedback on my PRs I haven't answered; my PRs with conflicts or failing checks; my PRs with no reviewer; and my PRs of the last 60 days grouped by Jira key, with their state and which of the two gatekeepers approved them.

For each PR it lists with failing checks, read the failed jobs' logs (`gh pr checks <number> -R <repo>` gives the job links, `gh run view <run id> -R <repo> --log-failed` the log) and leave the PR out of Blocked PRs when every failure is a flaky test, one that fails on timing rather than on the code's logic: a race, a timeout, or a background goroutine such as a ticker or heartbeat calling a mock the test set no expectation for. A rerun passes those, so they block nothing.

## 2. Jira

`searchJiraIssuesUsingJql` with fields `summary`, `status`, `comment`, once per query:

- my open tickets: `assignee = currentUser() AND statusCategory != Done`
- others' tickets where I'm mentioned: `comment ~ "<my accountId>" AND assignee != currentUser() AND updated >= -30d`

## Tickets to move

The workflow is Backlog → In Progress → In Review → Ready for Testing → Deployed. I move my tickets up to Ready for Testing; QA tests and moves them on from there, so a ticket in Ready for Testing or later is never mine to move. Match each of my open tickets to its PRs in the script's last section and flag it when a row fits:

| Status now                      | Its PRs                                                                             | Should be                                                 |
| ------------------------------- | ----------------------------------------------------------------------------------- | --------------------------------------------------------- |
| Backlog or another To Do status | at least one                                                                        | In Progress, or further when a row below fits its PRs     |
| In Progress                     | at least one open                                                                   | In Review                                                 |
| In Review                       | at least one open, and each open one approved by `rodenko-oleksandra` or `bodilych` | Ready for Testing                                         |
| In Progress or In Review        | none open, at least one merged                                                      | Ready for Testing, or Deployed for a ticket QA won't test |

A To Do ticket with no PRs is one I haven't started, so Backlog is still right for it. The approval rule holds whatever the other reviewers say: one approval from either of the two is my cue to hand the ticket to QA.

## Jira comments to answer

The searches return the newest five comments per ticket. Flag another person's comment that is newer than my latest comment on that ticket and wants something from me: a question, a request, a bug report or a mention of me (`data-user-id="<my accountId>"` in the body). Comments that only state requirements or decisions need no answer, and on tickets assigned to others only comments mentioning me count. Quote the comment in one line; a comment with only images reads as «screenshots only», since QA posts both test evidence and bug evidence that way and only I can tell which.

## Report

Sections in this order, each item on one line with its link and what to do, empty sections left out; when everything is empty, say so in one line:

1. Tickets to move: key, summary, status now → status to set, and the PR state that decides it.
2. Reviews I owe: review requests first, then PRs with new activity since my review.
3. Feedback on my PRs: who said what, where.
4. Blocked PRs: conflicts or failing checks.
5. PRs without reviewers.
6. Jira comments to answer.

Ticket links are `https://amomobile.atlassian.net/browse/<KEY>`; PR and comment links come from the script.
