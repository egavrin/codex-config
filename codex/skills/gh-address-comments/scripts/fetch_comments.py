#!/usr/bin/env python3
"""
Fetch all PR conversation comments + reviews + review threads (inline threads)
for the PR associated with the current git branch, by shelling out to:

  gh api graphql

Requires:
  - `gh auth login` already set up
  - current branch has an associated (open) PR

Usage:
  python fetch_comments.py > pr_comments.json
"""

from __future__ import annotations

import json
import subprocess
from typing import Any
from urllib.parse import urlsplit

QUERY = """\
query(
  $owner: String!,
  $repo: String!,
  $number: Int!,
  $commentsCursor: String,
  $reviewsCursor: String,
  $reviewThreadsCursor: String,
  $commentsActive: Boolean!,
  $reviewsActive: Boolean!,
  $reviewThreadsActive: Boolean!
) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      number
      url
      title
      state

      # Top-level "Conversation" comments (issue comments on the PR)
      comments(first: 100, after: $commentsCursor) @include(if: $commentsActive) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          body
          createdAt
          updatedAt
          author { login }
        }
      }

      # Review submissions (Approve / Request changes / Comment), with body if present
      reviews(first: 100, after: $reviewsCursor) @include(if: $reviewsActive) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          state
          body
          submittedAt
          author { login }
        }
      }

      # Inline review threads (grouped), includes resolved state
      reviewThreads(first: 100, after: $reviewThreadsCursor) @include(if: $reviewThreadsActive) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          isResolved
          isOutdated
          path
          line
          diffSide
          startLine
          startDiffSide
          originalLine
          originalStartLine
          resolvedBy { login }
          comments(first: 100) {
            nodes {
              id
              body
              createdAt
              updatedAt
              author { login }
            }
          }
        }
      }
    }
  }
}
"""


def _run(cmd: list[str], stdin: str | None = None) -> str:
    p = subprocess.run(cmd, input=stdin, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{p.stderr}")
    return p.stdout


def _run_json(cmd: list[str], stdin: str | None = None) -> dict[str, Any]:
    out = _run(cmd, stdin=stdin)
    try:
        return json.loads(out)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse JSON from command output: {e}\nRaw:\n{out}") from e


def _ensure_gh_authenticated() -> None:
    try:
        _run(["gh", "auth", "status"])
    except RuntimeError:
        raise RuntimeError("gh auth status failed. Check GitHub access and authentication.") from None


def get_current_pr_ref() -> tuple[str, str, int]:
    """The PR number belongs to the repository in its URL, even for a fork."""
    pr = _run_json(["gh", "pr", "view", "--json", "number,url"])
    parts = urlsplit(pr["url"]).path.strip("/").split("/")
    if len(parts) < 4 or parts[-2:] != ["pull", str(pr["number"])]:
        raise RuntimeError("Cannot identify the pull request repository from the GitHub URL")
    return parts[-4], parts[-3], int(pr["number"])


def fetch_all(owner: str, repo: str, number: int) -> dict[str, Any]:
    pages: dict[str, list[dict[str, Any]]] = {"comments": [], "reviews": [], "reviewThreads": []}
    cursors: dict[str, str | None] = dict.fromkeys(pages)
    pr_meta = None

    while cursors:
        cmd = ["gh", "api", "graphql", "-F", "query=@-", "-f", f"owner={owner}",
               "-f", f"repo={repo}", "-F", f"number={number}"]
        for field in pages:
            active = "true" if field in cursors else "false"
            cmd.extend(["-F", f"{field}Active={active}"])
            if cursor := cursors.get(field):
                cmd.extend(["-f", f"{field}Cursor={cursor}"])
        payload = _run_json(cmd, stdin=QUERY)

        if "errors" in payload and payload["errors"]:
            raise RuntimeError(f"GitHub GraphQL errors:\n{json.dumps(payload['errors'], indent=2)}")

        pr = payload["data"]["repository"]["pullRequest"]
        if pr_meta is None:
            pr_meta = {
                "number": pr["number"],
                "url": pr["url"],
                "title": pr["title"],
                "state": pr["state"],
                "owner": owner,
                "repo": repo,
            }

        for field, previous in list(cursors.items()):
            page = pr[field]
            pages[field].extend(page.get("nodes") or [])
            info = page["pageInfo"]
            if not info["hasNextPage"]:
                del cursors[field]
                continue
            cursor = info["endCursor"]
            if not cursor or cursor == previous:
                raise RuntimeError(f"GitHub returned a missing or unchanged cursor for {field}")
            cursors[field] = cursor

    assert pr_meta is not None
    return {
        "pull_request": pr_meta,
        "conversation_comments": pages["comments"],
        "reviews": pages["reviews"],
        "review_threads": pages["reviewThreads"],
    }


def main() -> None:
    _ensure_gh_authenticated()
    owner, repo, number = get_current_pr_ref()
    result = fetch_all(owner, repo, number)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
