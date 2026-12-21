#!/usr/bin/env python3
"""Exercise the installed-style GitHub helper with a disposable, offline gh executable."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HELPER = Path(__file__).resolve().parents[1] / "codex/skills/gh-address-comments/scripts/fetch_comments.py"
FIELDS = {"comments": "conversation_comments", "reviews": "reviews", "reviewThreads": "review_threads"}


def fake_gh():
    command = sys.argv[1:3]
    if command == ["auth", "status"]:
        return
    if command == ["pr", "view"]:
        print(json.dumps({"number": 7, "url": "https://example.invalid/fixture/app/pull/7",
                          "headRepositoryOwner": {"login": "fork"}, "headRepository": {"name": "copy"}}))
        return
    assert command == ["api", "graphql"], command
    query = sys.stdin.read()
    args = dict(arg.split("=", 1) for arg in sys.argv[3:] if "=" in arg)
    assert (args["owner"], args["repo"], args["number"]) == ("fixture", "app", "7")
    pr = {"number": 7, "url": "https://example.invalid/fixture/app/pull/7", "title": "Fixture", "state": "OPEN"}
    for field, count in zip(FIELDS, json.loads(os.environ["COUNTS"])):
        if args.get(field + "Active") == "false":
            assert f"@include(if: ${field}Active)" in query
            continue
        start = int(args.get(field + "Cursor", 0))
        end = min(start + 100, count)
        cursor = str(end)
        if os.environ.get("BAD_CURSOR") == "missing":
            cursor = None
        if os.environ.get("BAD_CURSOR") == "stuck" and start:
            cursor = str(start)
        pr[field] = {
            "nodes": [{"id": f"{field}-{i}"} for i in range(start, end)],
            "pageInfo": {"hasNextPage": end < count, "endCursor": cursor},
        }
    print(json.dumps({"data": {"repository": {"pullRequest": pr}}}))


def check():
    with tempfile.TemporaryDirectory() as tmp:
        gh = Path(tmp) / "gh"
        shutil.copyfile(__file__, gh)
        gh.chmod(0o700)
        env = {"PATH": tmp + os.pathsep + os.environ["PATH"], "HOME": tmp}
        for counts in [(1, 1, 1), (101, 1, 1), (1, 101, 201), (201, 101, 0), (0, 0, 0)]:
            env["COUNTS"] = json.dumps(counts)
            raw = subprocess.check_output([sys.executable, HELPER], env=env, cwd=tmp, timeout=15)
            result = json.loads(raw)
            for (field, key), count in zip(FIELDS.items(), counts):
                ids = [node["id"] for node in result[key]]
                assert ids == [f"{field}-{i}" for i in range(count)], (counts, field, len(ids))
        for error in ("missing", "stuck"):
            env.update(COUNTS="[201,0,0]", BAD_CURSOR=error)
            bad = subprocess.run([sys.executable, HELPER], env=env, cwd=tmp, timeout=15, capture_output=True)
            assert bad.returncode and b"cursor" in bad.stderr.lower(), bad.stderr
        print("PASS: fork PR, ordered pages, empty lists, unequal lengths, missing and stuck cursors")


if __name__ == "__main__":
    fake_gh() if Path(sys.argv[0]).name == "gh" else check()
