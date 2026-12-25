"""Opens one pull request for each possible new service, so a person decides whether it goes in the app.

    python3 azure-lifecycle/new_services.py drafts.json --report report.md

check_updates.py writes drafts.json. This runs in the weekly check, after its own changes are on main.
Each pull request changes only services.json; the page is rebuilt when it is merged. Anything that can't
be opened as a pull request goes in the report instead, so no notice is lost.
"""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

import catalog

ROOT = catalog.HERE.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "ws360/LabTime")
STAGE = {"GA": "generally available", "Preview": "in preview"}


def run(*command: str, text: str | None = None) -> str:
    result = subprocess.run(command, cwd=ROOT, input=text, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"{' '.join(command[:3])}: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


def api(method: str, path: str, **fields):
    return json.loads(run("gh", "api", "-X", method, f"repos/{REPO}/{path}", "--input", "-", text=json.dumps(fields)))


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60]


def branch_for(name: str, status: str) -> str:
    return f"new-service/{slug(name)}-{status.lower()}"


def insert(services: list[dict], entry: dict) -> list[dict]:
    """In its alphabetical place, so two new services rarely touch the same lines."""
    order = lambda s: (s["category"].lower(), s["name"].lower())
    at = next((i for i, s in enumerate(services) if order(s) > order(entry)), len(services))
    return services[:at] + [entry] + services[at:]


def body(draft: dict, safe) -> str:
    e = draft["entry"]
    day = e.get("gaDate") or e.get("previewDate")
    under = ", ".join(draft["products"])
    return "\n".join([
        f"Microsoft announced **{safe(e['name'])}** on {day}. It's {STAGE[e['status']]}, and it isn't in the app yet.",
        "",
        f"[Read Microsoft's notice]({e['sourceUrl']})",
        "",
        "| Field | Draft |", "|---|---|",
        f"| Category | {e['category']}{'' if draft['categoryFound'] else ' (a guess: Microsoft gave none)'} |",
        f"| Status | {e['status']} |",
        f"| Date | {day}, the day Microsoft published the notice |",
        f"| Description | {safe(e['description'])} |",
        "",
        *([f"Microsoft files this under **{safe(under)}**, so check that it isn't just a feature of that.", ""] if under else []),
        "- **A real service?** Merge this. The app updates by itself a minute or two later.",
        "- **Only a feature?** Close this. You won't be asked about this notice again.",
        "- **Needs a fix?** Edit `azure-lifecycle/services.json` on this branch first. The description is taken from Microsoft's notice, so reword it if it reads badly.",
        "",
        "The weekly check opened this. It checked that the entry is complete and that the name isn't already in the list.",
    ])


def propose(draft: dict, safe) -> str:
    e = draft["entry"]
    branch, owner = branch_for(e["name"], e["status"]), REPO.split("/")[0]
    find = lambda b, state: json.loads(run("gh", "api", f"repos/{REPO}/pulls?state={state}&head={owner}:{b}"))
    if find(branch, "all"):
        return f"{e['name']}: already asked"

    run("git", "switch", "--quiet", "--force-create", branch, "origin/main")
    services = insert(catalog.read(catalog.SERVICES_FILE), e)
    if wrong := catalog.problems(services):
        raise RuntimeError("; ".join(wrong))
    catalog.save(catalog.SERVICES_FILE, services)
    run("git", "commit", "--quiet", "-m", f"Add {e['name']}", "--", str(catalog.SERVICES_FILE))
    run("git", "push", "--quiet", "--force", "origin", f"HEAD:refs/heads/{branch}")
    pull = api("POST", "pulls", title=f"New Azure service? {e['name']}", head=branch, base="main", body=body(draft, safe))

    if e["status"] == "GA":      # a preview still waiting for an answer is out of date now
        for old in find(branch_for(e["name"], "Preview"), "open"):
            api("PATCH", f"pulls/{old['number']}", state="closed")
            api("POST", f"issues/{old['number']}/comments", body=f"Now generally available. Replaced by #{pull['number']}.")
    return f"{e['name']}: {pull['html_url']}"


def main():
    from check_updates import safe
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("drafts", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    failed = []
    for draft in json.loads(args.drafts.read_text(encoding="utf-8")) if args.drafts.exists() else []:
        try:
            print(propose(draft, safe))
        except RuntimeError as error:
            print(f"::warning::{draft['entry']['name']}: {str(error)[:300]}".replace("\n", " "))
            failed.append(draft["entry"])
    if failed:
        old = args.report.read_text(encoding="utf-8") if args.report.exists() else ""
        lines = ["## Possible new services", "", "These couldn't be opened as pull requests. If this keeps happening, turn on **Settings > Actions > General > "
                 "Allow GitHub Actions to create and approve pull requests**. To add one by hand, edit `azure-lifecycle/services.json`.", ""]
        lines += [f"- [ ] [{safe(e['name'])}]({e['sourceUrl']}), {STAGE[e['status']]}" for e in failed]
        args.report.write_text(old + "\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
