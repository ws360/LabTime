"""Reads, checks and saves services.json, and puts it into azure-lifecycle.html.

    python3 azure-lifecycle/catalog.py     run after editing services.json

The page holds its own copy of the data, so it also works when opened from a folder.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERVICES_FILE = HERE / "services.json"
STATE_FILE = HERE / "check_state.json"
PAGE = HERE.parent / "azure-lifecycle.html"
STATUSES = ("GA", "Preview", "Deprecated", "End of Life")
DATES = ("previewDate", "gaDate", "deprecatedDate", "eolDate", "checkedOn")
FIELDS = {"name", "category", "description", "status", "replacement", "notes", "steps", "sourceUrl", *DATES}
BLOCK = re.compile(r'(<script type="application/json" id="data">).*?(</script>)', re.S)


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def problems(services: list[dict]) -> list[str]:
    found, names = [], set()
    for s in services:
        name = s.get("name", "(no name)")
        if name in names:
            found.append(f"{name}: listed twice")
        names.add(name)
        found += [f"{name}: {f} is missing" for f in ("name", "category", "description", "status") if not s.get(f)]
        found += [f"{name}: unknown field {f}" for f in sorted(set(s) - FIELDS)]
        if s.get("status") not in STATUSES:
            found.append(f"{name}: status must be one of {', '.join(STATUSES)}")
        for f in DATES:
            try:
                s.get(f) and date.fromisoformat(s[f])
            except ValueError:
                found.append(f"{name}: {f} must look like 2028-09-30")
        if s.get("status") in ("Deprecated", "End of Life") and not s.get("checkedOn"):
            found.append(f"{name}: check it against Microsoft and set checkedOn")
        if not s.get("sourceUrl", "https://").startswith("https://"):
            found.append(f"{name}: sourceUrl must start with https://")
    return found


def page_data(services: list[dict], state: dict) -> str:
    data = json.dumps({"lastChecked": state["lastChecked"], "services": services}, ensure_ascii=False, separators=(",", ":"))
    return data.replace("<", "\\u003c")     # so the data can never end the script block


def build():
    services = read(SERVICES_FILE)
    found = problems(services)
    if found:
        raise SystemExit("services.json needs fixing:\n  " + "\n  ".join(found))
    html = PAGE.read_text(encoding="utf-8")
    if len(BLOCK.findall(html)) != 1:
        raise SystemExit("azure-lifecycle.html must have exactly one data block")
    data = page_data(services, read(STATE_FILE))
    PAGE.write_text(BLOCK.sub(lambda m: m[1] + data + m[2], html), encoding="utf-8", newline="\n")
    print(f"azure-lifecycle.html now holds {len(services)} services.")


if __name__ == "__main__":
    sys.exit(build())
