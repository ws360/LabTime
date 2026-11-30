#!/usr/bin/env python3
"""Build content/docs.json from the Markdown files in content/.

Each doc is one file, content/<id>.md, where <id> becomes its address (#doc-<id>).
Front matter between --- lines sets the metadata:

    ---
    title: Running LocalStack on EVE-NG Pro
    section: EVE-NG            # group heading in the library (default EVE-NG)
    category: LocalStack       # tab in the library (default General)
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
        "section": meta.get("section") or "EVE-NG",
        "category": meta.get("category") or "General",
        "tags": meta.get("tags") if isinstance(meta.get("tags"), list) else [],
        "summary": meta.get("summary", ""),
        "created": meta.get("created", ""),
        "updated": meta.get("updated") or meta.get("created", ""),
        "body": body.lstrip("\n"),
    }
    if len(json.dumps(doc).encode()) > LIMIT:
        raise SystemExit(f"{path.name}: larger than {LIMIT // 1000} KB, split it into two docs")
    return doc


def main() -> int:
    docs = [parse(p) for p in sorted(CONTENT.glob("*.md"))]
    OUT.write_text(json.dumps(docs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} with {len(docs)} doc(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
