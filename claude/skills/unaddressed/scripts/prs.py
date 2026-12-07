#!/usr/bin/env python3
import json
import re
import subprocess
from datetime import date, timedelta

ORG = "amomama"
MAX_PRS = 100
MAX_THREADS = 50
MAX_THREAD_COMMENTS = 20
MAX_COMMENTS = 30
MAX_REVIEWS = 30
MAX_LATEST_REVIEWS = 20
MAX_REVIEW_REQUESTS = 20
GATEKEEPERS = ("rodenko-oleksandra", "bodilych")
JIRA_KEY = re.compile(r"\bAT-\d+\b")
LOOKBACK_DAYS = 60
SNIPPET_LENGTH = 150
BOT = "Bot"
APPROVED = "APPROVED"
CHANGES_REQUESTED = "CHANGES_REQUESTED"
CONFLICTING = "CONFLICTING"
FAILED_CHECKS = ("FAILURE", "ERROR")
REVIEW_REQUESTED_SEARCH = f"org:{ORG} is:pr is:open draft:false review-requested:@me"
REVIEWED_SEARCH = f"org:{ORG} is:pr is:open draft:false reviewed-by:@me -author:@me"
MINE_SEARCH = f"org:{ORG} is:pr is:open draft:false author:@me"
RECENT_SEARCH = f"org:{ORG} is:pr author:@me updated:>={{since}}"
QUERY = """
query($requested: String!, $reviewed: String!, $mine: String!, $recent: String!,
      $prs: Int!, $threads: Int!, $threadComments: Int!, $comments: Int!, $reviews: Int!,
      $latestReviews: Int!, $requests: Int!) {
  viewer { login }
  requested: search(query: $requested, type: ISSUE, first: $prs) { nodes { ...base } }
  reviewed: search(query: $reviewed, type: ISSUE, first: $prs) { nodes { ...detail } }
  mine: search(query: $mine, type: ISSUE, first: $prs) { nodes { ...detail } }
  recent: search(query: $recent, type: ISSUE, first: $prs) {
    nodes {
      ... on PullRequest {
        ...base
        state isDraft headRefName
        latestReviews(first: $latestReviews) { nodes { state author { login __typename } } }
      }
    }
  }
}
fragment base on PullRequest {
  number title url
  author { login }
  repository { nameWithOwner }
}
fragment detail on PullRequest {
  ...base
  mergeable
  reviewRequests(first: $requests) { nodes { id } }
  latestReviews(first: $latestReviews) { nodes { state submittedAt author { login __typename } } }
  reviews(last: $reviews) { nodes { url body state submittedAt author { login __typename } } }
  commits(last: 1) { nodes { commit { committedDate statusCheckRollup { state } } } }
  comments(last: $comments) { nodes { url createdAt body author { login __typename } } }
  reviewThreads(first: $threads) {
    nodes {
      isResolved path line
      comments(last: $threadComments) { nodes { url createdAt body author { login __typename } } }
    }
  }
}
"""


def fetch():
    since = date.today() - timedelta(days=LOOKBACK_DAYS)
    output = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={QUERY}",
         "-f", f"requested={REVIEW_REQUESTED_SEARCH}", "-f", f"reviewed={REVIEWED_SEARCH}",
         "-f", f"mine={MINE_SEARCH}", "-f", f"recent={RECENT_SEARCH.format(since=since)}",
         "-F", f"prs={MAX_PRS}", "-F", f"threads={MAX_THREADS}", "-F", f"threadComments={MAX_THREAD_COMMENTS}",
         "-F", f"comments={MAX_COMMENTS}", "-F", f"reviews={MAX_REVIEWS}",
         "-F", f"latestReviews={MAX_LATEST_REVIEWS}", "-F", f"requests={MAX_REVIEW_REQUESTS}"],
        capture_output=True, text=True, check=True,
    ).stdout
    data = json.loads(output)["data"]
    return data["viewer"]["login"], {
        key: [pr for pr in data[key]["nodes"] if pr] for key in ("requested", "reviewed", "mine", "recent")
    }


def is_person(author):
    return bool(author) and author["__typename"] != BOT


def is_other(author, me):
    return is_person(author) and author["login"] != me


def snippet(body):
    return '"' + " ".join(body.split())[:SNIPPET_LENGTH] + '"'


def head(pr):
    return f"{pr['repository']['nameWithOwner']}#{pr['number']} {pr['title']}"


def location(thread):
    return f"{thread['path']}:{thread['line']}" if thread["line"] is not None else thread["path"]


def head_date(pr):
    return pr["commits"]["nodes"][0]["commit"]["committedDate"]


def open_threads(pr):
    for thread in pr["reviewThreads"]["nodes"]:
        comments = thread["comments"]["nodes"]
        if not thread["isResolved"] and comments:
            yield thread, comments


def requested_section(prs):
    return [f"{head(pr)} — by {pr['author']['login']} — {pr['url']}" for pr in prs]


def reviewed_section(prs, me, skip):
    lines = []
    for pr in prs:
        if pr["url"] in skip:
            continue
        mine = next((r for r in pr["latestReviews"]["nodes"] if r["author"] and r["author"]["login"] == me), None)
        if mine and mine["state"] != APPROVED and head_date(pr) > mine["submittedAt"]:
            lines.append(f"{head(pr)} — new commits since my review on {mine['submittedAt'][:10]} — {pr['url']}")
        for thread, comments in open_threads(pr):
            last = comments[-1]
            if is_other(last["author"], me) and any(c["author"] and c["author"]["login"] == me for c in comments):
                lines.append(f"{head(pr)} — reply from {last['author']['login']} at {location(thread)}: "
                             f"{snippet(last['body'])} — {last['url']}")
    return lines


def feedback_section(prs, me):
    lines = []
    for pr in prs:
        committed = head_date(pr)
        for thread, comments in open_threads(pr):
            last = comments[-1]
            if is_other(last["author"], me):
                lines.append(f"{head(pr)} — {last['author']['login']} at {location(thread)}: "
                             f"{snippet(last['body'])} — {last['url']}")
        mine = [c["createdAt"] for c in pr["comments"]["nodes"] if c["author"] and c["author"]["login"] == me]
        threshold = max([committed] + mine)
        posts = [(c["createdAt"], c) for c in pr["comments"]["nodes"]]
        posts += [(r["submittedAt"], r) for r in pr["reviews"]["nodes"] if r["submittedAt"]]
        for created, post in sorted(posts, key=lambda item: item[0]):
            if is_other(post["author"], me) and post["body"].strip() and created > threshold:
                lines.append(f"{head(pr)} — {post['author']['login']} commented: {snippet(post['body'])} — {post['url']}")
        for review in pr["latestReviews"]["nodes"]:
            if (review["state"] == CHANGES_REQUESTED and is_other(review["author"], me)
                    and review["submittedAt"] > committed):
                lines.append(f"{head(pr)} — {review['author']['login']} requested changes — {pr['url']}")
    return lines


def blocked_section(prs):
    lines = []
    for pr in prs:
        if pr["mergeable"] == CONFLICTING:
            lines.append(f"{head(pr)} — merge conflicts — {pr['url']}")
        rollup = pr["commits"]["nodes"][0]["commit"]["statusCheckRollup"]
        if rollup and rollup["state"] in FAILED_CHECKS:
            lines.append(f"{head(pr)} — checks failing — {pr['url']}")
    return lines


def without_reviewers_section(prs, me):
    return [
        f"{head(pr)} — {pr['url']}" for pr in prs
        if not pr["reviewRequests"]["nodes"]
        and not any(is_other(r["author"], me) for r in pr["latestReviews"]["nodes"])
    ]


def jira_section(prs):
    keys = {}
    for pr in prs:
        state = "draft" if pr["isDraft"] and pr["state"] == "OPEN" else pr["state"].lower()
        approvers = {r["author"]["login"] for r in pr["latestReviews"]["nodes"]
                     if r["state"] == APPROVED and r["author"]}
        approved = [login for login in GATEKEEPERS if login in approvers]
        entry = f"{pr['repository']['nameWithOwner']}#{pr['number']} {state}"
        if approved:
            entry += f", approved by {', '.join(approved)}"
        for key in set(JIRA_KEY.findall(pr["title"]) + JIRA_KEY.findall(pr["headRefName"])):
            keys.setdefault(key, []).append(entry)
    return [f"{key}: {'; '.join(entries)}" for key, entries in sorted(keys.items())]


def show(title, lines):
    print(f"## {title}")
    print("\n".join(lines) if lines else "none")
    print()


def main():
    me, found = fetch()
    requested = {pr["url"] for pr in found["requested"]}
    show("Review requested from me", requested_section(found["requested"]))
    show("PRs I reviewed with new activity", reviewed_section(found["reviewed"], me, requested))
    show("Feedback on my PRs", feedback_section(found["mine"], me))
    show("My PRs blocked", blocked_section(found["mine"]))
    show("My PRs without reviewers", without_reviewers_section(found["mine"], me))
    show("My PRs by Jira key", jira_section(found["recent"]))


if __name__ == "__main__":
    main()
