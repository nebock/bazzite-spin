#!/usr/bin/env python3
"""usage: changelog.py OLD NEW. Writes changelog.md and description.txt."""
import os
import sys


def load(path):
    pkgs = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                name, ver = line.split()
                if name != "gpg-pubkey":
                    pkgs.setdefault(name, set()).add(ver)
    return {n: ", ".join(sorted(v)) for n, v in pkgs.items()}


old, new = load(sys.argv[1]), load(sys.argv[2])

sections = {
    "Changed": [f"{n}: {old[n]} → {new[n]}" for n in sorted(old.keys() & new.keys()) if old[n] != new[n]],
    "Added": [f"{n} {new[n]}" for n in sorted(new.keys() - old.keys())],
    "Removed": [f"{n} {old[n]}" for n in sorted(old.keys() - new.keys())],
}

if not old:
    md = summary = "First build with package tracking."
    changed = True
else:
    changed = any(sections.values())
    md = "\n\n".join(
        f"## {title}\n" + "\n".join(f"- {i}" for i in items)
        for title, items in sections.items() if items
    ) or "No package changes."
    summary = ", ".join(f"{len(i)} {t.lower()}" for t, i in sections.items())
    items = [i for s in sections.values() for i in s]
    if items:
        summary += ": " + "; ".join(items)

# GHCR shows at most 512 characters of the description
if len(summary) > 512:
    summary = summary[:511] + "…"

with open("changelog.md", "w") as f:
    f.write(md[:120000] + "\n")  # release bodies are size limited
with open("description.txt", "w") as f:
    f.write(summary)
if "GITHUB_OUTPUT" in os.environ:
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"changed={str(changed).lower()}\n")
