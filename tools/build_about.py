#!/usr/bin/env python3
"""Build the repo's GitHub "About" description from the guides in content/.

Each guide can set a short label in its front matter:

    about: lab DNS/DHCP

The description lists every label once, in this order: lab guides oldest first,
then apps and tools (section d'Forge) oldest first. A group (such as Linux-Flags)
counts once: put `about:` on any one of its pages. Overview pages are skipped.
A guide with no `about:` falls back to its group name, or its title up to the
first ":" or "(".

Usage:
    python3 tools/build_about.py           # print the description
    python3 tools/build_about.py --check   # also list each guide's label
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

PREFIX = "Workstation360's EVE-NG Pro home-lab runbooks: "
SUFFIX = ", with copy-ready commands and real error messages."
APPS_SECTION = "d'Forge"
LIMIT = 350  # GitHub's maximum description length


def front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            line = line.split(" #", 1)[0].rstrip()
            if ":" in line and line.strip():
                key, val = line.split(":", 1)
                meta[key.strip()] = val.strip().strip("'\"")
    return meta


def fallback(meta: dict, stem: str) -> str:
    if meta.get("group"):
        return meta["group"]
    title = meta.get("title") or stem
    return re.split(r"\s*[:(]", title, maxsplit=1)[0].strip()


def labels() -> list:
    entries = {}  # key -> (is_app, created, label, from_about)
    for path in sorted(CONTENT.glob("*.md")):
        meta = front_matter(path)
        if str(meta.get("overview", "")).lower() == "true":
            continue
        key = ("group", meta["group"]) if meta.get("group") else ("doc", path.stem)
        is_app = meta.get("section", "") == APPS_SECTION
        created = meta.get("created", "")
        about = meta.get("about", "")
        label = about or fallback(meta, path.stem)
        old = entries.get(key)
        if old is None:
            entries[key] = [is_app, created, label, bool(about), path.name]
        else:  # a group: keep its earliest date, and an explicit about: wins
            old[1] = min(old[1], created) if old[1] and created else (old[1] or created)
            if about and not old[3]:
                old[2], old[3], old[4] = about, True, path.name
    ordered = sorted(entries.values(), key=lambda e: (e[0], e[1]))
    seen, out = set(), []
    for is_app, created, label, from_about, name in ordered:
        if label.lower() not in seen:
            seen.add(label.lower())
            out.append((label, from_about, name))
    return out


def join(items: list) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def description(items: list) -> str:
    if not items:
        return PREFIX.rstrip(": ") + SUFFIX.lstrip(",")
    kept = list(items)
    while True:
        text = PREFIX + join(kept + (["more"] if len(kept) < len(items) else [])) + SUFFIX
        if len(text) <= LIMIT or len(kept) == 1:
            return text[:LIMIT]
        kept.pop()


if __name__ == "__main__":
    found = labels()
    if "--check" in sys.argv:
        for label, from_about, name in found:
            print(f"{'about' if from_about else 'fallback':8}  {label}  ({name})", file=sys.stderr)
    print(description([label for label, _, _ in found]))
