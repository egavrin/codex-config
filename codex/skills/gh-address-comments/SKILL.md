---
name: gh-address-comments
description: "Address review/issue comments on the open GitHub PR for the current branch with the gh CLI. First, do a check of gh authentication. If authentication is absent, ask the user to authenticate."
metadata:
  short-description: Address comments in a GitHub PR review
---

# PR Comment Handler

1. Check the existing GitHub CLI session with `gh auth status`. Keep credentials out of the report.
2. If authentication is missing, ask the user to sign in with `gh auth login`.
3. If access fails, distinguish network restrictions, permissions, and rate limits. Report the specific blocker.
   Use the active permission policy. A rate limit does not require another login.
4. Run [the comment collector](scripts/fetch_comments.py) for the current branch.
   It paginates conversation comments, reviews, and review threads separately.
   Each thread includes up to 100 replies. Check longer threads separately before you report complete coverage.
5. Number the items and summarize their requested changes. If the user has not selected a scope, ask which items to address.
6. Apply and verify the requested fixes. Preserve unrelated edits.
