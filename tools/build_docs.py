#!/usr/bin/env python3
"""Build content/docs.json and the README guide list from the Markdown files in content/.

Each doc is one file, content/<id>.md, where <id> becomes its address (#doc-<id>).
Front matter between --- lines sets the metadata:

    ---
    title: Running LocalStack on EVE-NG Pro
    section: eve-ng            # group heading in the library (default eve-ng)
    category: LocalStack       # tab in the library (default General)
    embed: flagforge.html      # optional: a page in the repo root shown below the text
    group: FlagForge           # optional: show as a sub-page under this heading in the sidebar;
                               # a group counts as one guide (address #doc-<group>, e.g. #doc-flagforge)
    group_title: FlagForge: rsync & tar command builder   # optional, on any one page: the guide's title in lists
    order: 1                   # optional: position within the group
    logo: assets/localstack-1.png   # optional: a .png in assets/ shown faded in the guide's header
    overview: true             # optional: the platform's overview (landing) page; not counted as a guide
    list_title: Apps and tools # optional, overview pages: heading of the generated guide list (default Guides)
    headline: Apps and tools built in the lab   # optional, overview pages: big line in the green banner
    lede: One or two sentences under the headline.  # optional, overview pages (default: summary)
    tags: [localstack, docker]
    summary: One line shown in the library.
    created: 2026-11-30T07:20:00Z
    updated: 2026-11-30T08:05:00Z
    ---

Usage: python3 tools/build_docs.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = CONTENT / "docs.json"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")
EMBED_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}\.html$")
LIMIT = 250_000  # same per-doc limit as the live editor


def parse(path: Path) -> dict:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if m:
        body = m.group(2)
        for line in m.group(1).splitlines():
            line = line.split(" #", 1)[0].rstrip()
            if not line.strip() or ":" not in line:
                continue
            key, val = line.split(":", 1)
            key, val = key.strip(), val.strip()
            if val.startswith("[") and val.endswith("]"):
                meta[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip()]
            else:
                meta[key] = val.strip("'\"")
    doc_id = path.stem
    if not ID_RE.match(doc_id):
        raise SystemExit(f"{path.name}: file name must be lowercase letters, digits and hyphens")
    doc = {
        "id": doc_id,
        "title": meta.get("title") or doc_id,
        "section": meta.get("section") or "eve-ng",
        "category": meta.get("category") or "General",
        "tags": meta.get("tags") if isinstance(meta.get("tags"), list) else [],
        "summary": meta.get("summary", ""),
        "created": meta.get("created", ""),
        "updated": meta.get("updated") or meta.get("created", ""),
        "body": body.lstrip("\n"),
    }
    embed = meta.get("embed", "")
    if embed:
        if not EMBED_RE.match(embed) or not (ROOT / embed).is_file():
            raise SystemExit(f"{path.name}: embed must name an .html file in the repo root")
        doc["embed"] = embed
    logo = meta.get("logo", "")
    if logo:
        if not re.match(r"^assets/[a-z0-9][a-z0-9-]{0,60}\.png$", logo) or not (ROOT / logo).is_file():
            raise SystemExit(f"{path.name}: logo must name a .png file in assets/, e.g. assets/localstack-1.png")
        doc["logo"] = logo
    if str(meta.get("overview", "")).lower() == "true":
        doc["overview"] = True
        if meta.get("list_title"):
            doc["listTitle"] = meta["list_title"]
        for key in ("headline", "lede"):
            if meta.get(key):
                doc[key] = meta[key]
    if meta.get("group"):
        doc["group"] = meta["group"]
        if meta.get("group_title"):
            doc["groupTitle"] = meta["group_title"]
        try:
            doc["order"] = int(meta.get("order", 0))
        except ValueError:
            raise SystemExit(f"{path.name}: order must be a whole number")
    if len(json.dumps(doc).encode()) > LIMIT:
        raise SystemExit(f"{path.name}: larger than {LIMIT // 1000} KB, split it into two docs")
    return doc


README = ROOT / "README.md"
SITE_URL = "https://labtime.workstation360.net/"
START, END = "<!-- guides:start -->", "<!-- guides:end -->"


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:72] or "doc"


def short_title(d: dict) -> str:
    """A sub-page's title without its group prefix: "FlagForge — Overview" -> "Overview"."""
    t = d["title"]
    if t.startswith(d["group"]):
        rest = re.sub(r"^\s*[:\u2014\u2013-]\s*", "", t[len(d["group"]):])
        return rest or t
    return t


def guides(docs: list) -> list:
    """One entry per guide: a single page, or a group of sub-pages counted once."""
    out, groups = [], {}
    for d in docs:
        if d.get("overview"):
            continue
        if d.get("group"):
            groups.setdefault(d["group"], []).append(d)
        else:
            out.append({**d, "pages": [d], "address": d["id"]})
    for name, kids in groups.items():
        kids.sort(key=lambda k: (k.get("order", 0), k["title"]))
        f = kids[0]
        title = next((k["groupTitle"] for k in kids if k.get("groupTitle")), name)
        tags = list(dict.fromkeys(t for k in kids for t in k["tags"]))[:12]
        out.append({**f, "title": title, "tags": tags, "pages": kids, "address": slugify(name),
                    "updated": max(k["updated"] for k in kids)})
    return out


def guides_markdown(docs: list) -> str:
    """The README's guide list: grouped by section, then category, newest first."""
    if not docs:
        return "_No guides yet._"
    out = []
    for section in sorted({d["section"] for d in docs}, key=str.lower):
        out.append(f"### {section}\n")
        in_section = [d for d in docs if d["section"] == section]
        for o in (d for d in in_section if d.get("overview")):
            out.append(f"[Overview](content/{o['id']}.md) · [Read on the site]({SITE_URL}#doc-{o['id']})\n")
        for category in sorted({d["category"] for d in in_section if not d.get("overview")}, key=str.lower):
            out.append(f"**{category}**\n")
            for g in sorted(guides([d for d in in_section if d["category"] == category]),
                            key=lambda g: g["updated"], reverse=True):
                line = f"- [{g['title']}](content/{g['pages'][0]['id']}.md)"
                if g["summary"]:
                    line += f" — {g['summary']}"
                line += f" · [Read on the site]({SITE_URL}#doc-{g['address']})"
                if g["tags"]:
                    line += "  \n  " + " ".join(f"`{t}`" for t in g["tags"])
                out.append(line)
                if len(g["pages"]) > 1:
                    for p in g["pages"]:
                        out.append(f"  - [{short_title(p)}](content/{p['id']}.md) · [Read on the site]({SITE_URL}#doc-{p['id']})")
            out.append("")
    return "\n".join(out).rstrip()


def update_readme(docs: list) -> bool:
    if not README.exists():
        return False
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        print("README.md has no guide markers; skipped")
        return False
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{guides_markdown(docs)}\n{END}{tail}"
    if new != text:
        README.write_text(new, encoding="utf-8")
        return True
    return False


def main() -> int:
    docs = [parse(p) for p in sorted(CONTENT.glob("*.md"))]
    OUT.write_text(json.dumps(docs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} with {len(docs)} doc(s)")
    print("README.md guide list " + ("updated" if update_readme(docs) else "unchanged"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
