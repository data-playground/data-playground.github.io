#!/usr/bin/env python3
"""Claude Code hook: no commits on main, no pushes to main, no merging of pull requests.

Only Claude sessions are affected. It catches the usual ways to write these commands, not every possible one.
"""
import json
import re
import shlex
import subprocess
import sys

event = json.load(sys.stdin)
command = event.get("tool_input", {}).get("command", "")


def block(reason):
    print(f"Blocked: {reason} Work on a branch and open a pull request; the owner merges.", file=sys.stderr)
    sys.exit(2)


def current_branch():
    r = subprocess.run(["git", "branch", "--show-current"], cwd=event.get("cwd") or None, capture_output=True, text=True)
    return r.stdout.strip()


for part in re.split(r"&&|\|\||[;|\n]", command):
    try:
        words = shlex.split(part)
    except ValueError:
        words = part.split()
    if words[:3] == ["gh", "pr", "merge"]:
        block("Claude does not merge pull requests.")
    if words[:2] == ["gh", "api"] and any(re.search(r"/pulls/\d+/merge$", w) for w in words):
        block("Claude does not merge pull requests.")
    if "git" not in words:
        continue
    words = words[words.index("git") + 1:]
    while words and words[0].startswith("-"):  # global options, such as -C <path>
        words = words[2:] if words[0] in ("-C", "-c") else words[1:]
    if not words:
        continue
    if words[0] == "commit" and current_branch() == "main":
        block("this would commit on main.")
    if words[0] == "push":
        refs = [w for w in words[1:] if not w.startswith("-")][1:]
        targets = [r.lstrip("+").split(":")[-1].removeprefix("refs/heads/") for r in refs]
        if "main" in targets or {"--all", "--mirror"} & set(words):
            block("this would push to main.")
        if (not refs or "HEAD" in targets) and current_branch() == "main":
            block("this would push to main.")
