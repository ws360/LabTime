"""Checks Microsoft's Azure Updates feed and updates the services in Microsoft Azure Lifecycle Manager.

    python3 azure-lifecycle/check_updates.py --dry-run    show what would change, save nothing
    python3 azure-lifecycle/check_updates.py              update services.json and the page

A change is made only when a notice is about a whole service in the list and gives an exact
date. Most notices cover one feature, version or region. Those go in the report for a person
to read. Uses only the Python standard library.
"""
import argparse
import html
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import catalog

SERVICES = catalog.read(catalog.SERVICES_FILE)

FEED = "https://www.microsoft.com/releasecommunications/api/v2/azure"
PAGE = 100
OVERLAP_DAYS = 7      # look back a little further than the last check, in case a notice appears late
KEEP_SEEN_DAYS = 60
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
MONTH = "(" + "|".join(f"{m[:3]}(?:{m[3:]})?" if len(m) > 3 else m for m in MONTHS) + r")\.?"
DATE = re.compile(rf"\b(?:{MONTH}\s+(\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s+(20\d\d)"
                  rf"|(\d{{1,2}})(?:st|nd|rd|th)?\s+{MONTH},?\s+(20\d\d))\b", re.I)
RETIRES = re.compile(r"\s+(?:will be retired|will be retiring|will retire|is being retired|is retiring|to be retired|retires|retirement)\b", re.I)


# ── Reading the feed ──

def get(params: dict) -> list[dict]:
    request = urllib.request.Request(f"{FEED}?{urllib.parse.urlencode(params, quote_via=urllib.parse.quote)}",
                                     headers={"User-Agent": "LabTime azure-lifecycle", "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return json.load(response)["value"]
        except (OSError, ValueError, KeyError):
            if attempt == 3:
                raise
            time.sleep(5 * 2 ** attempt)


def fetch(since: date) -> list[dict]:
    items, skip = [], 0
    while True:
        page = get({"$filter": f"modified ge {since.isoformat()}T00:00:00Z", "$orderby": "modified asc",
                    "$top": PAGE, "$skip": skip})
        items += page
        if len(page) < PAGE:
            break
        skip += PAGE
    if not items and not get({"$top": 1}):
        raise RuntimeError("Microsoft's feed returned nothing at all, so this check can't be trusted.")
    return items


# ── Understanding a notice ──

def clean(text: str) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    return re.sub(r"\s+", " ", re.sub("[\u200b\ufeff]", "", text)).strip()


def key(name: str) -> str:
    """'Azure Key Vault' and 'Key Vault' are the same service."""
    name = re.sub(r"\([A-Z]{2,5}\)", " ", name)                    # (AKS)
    name = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
    return re.sub(r"^(?:the )?(?:microsoft |azure )+", "", name)


CATALOG = {key(s["name"]): s for s in SERVICES}
# "Azure Cosmos DB (NoSQL)" also makes "Cosmos DB" a known name, so its features are not taken for new services.
KNOWN = set(CATALOG) | {key(s["name"].split(" (")[0]) for s in SERVICES}


def find_dates(text: str) -> list[date]:
    found = []
    for m in DATE.finditer(text):
        month, day, year = (m[1], m[2], m[3]) if m[1] else (m[5], m[4], m[6])
        try:
            found.append(date(int(year), [x[:3].lower() for x in MONTHS].index(month[:3].lower()) + 1, int(day)))
        except ValueError:
            pass
    return found


def retirement_date(item: dict):
    """The exact day, but only if the text gives one that agrees with the month in the feed."""
    months = {(a.get("year"), a.get("month")) for a in item.get("availabilities") or [] if a.get("ring") == "Retirement"}
    if len(months) != 1:
        return None
    for text in (item["title"], item.get("description")):
        dates = {d for d in find_dates(clean(text)) if (d.year, MONTHS[d.month - 1]) in months}
        if dates:
            return dates.pop() if len(dates) == 1 else None
    return None


def retired_service(title: str):
    """The service being retired, or None if the title is about anything narrower."""
    title = re.sub(r"^(?:retirement(?: update| notice)?|update)\s*:\s*", "", clean(title), flags=re.I)
    m = RETIRES.search(title)
    subject, rest = (title[:m.start()], title[m.end():]) if m else (title, "")
    # Anything left after the date, such as "in China", means it is not the whole service.
    rest = re.sub(r"\b(?:on|by|in|at)\b", " ", DATE.sub(" ", rest), count=1, flags=re.I)
    if re.search(r"\w", rest):
        return None
    return CATALOG.get(key(subject))


def split_title(title: str):
    m = re.match(r"\s*(generally available|public preview)\s*:\s*(.+)", clean(title), re.I)
    return (m[1].lower(), m[2].strip()) if m else (None, "")


def may_be_new_service(name: str) -> bool:
    if not re.match(r"(?:Azure|Microsoft) \w", name) or len(name.split()) > 6:
        return False
    if re.search(r"\b(?:in|for|on|with|now|support|supports|via|from|to|and|updates?|sdk)\b", name, re.I):
        return False
    padded = f" {key(name)} "
    return not any(f" {known} " in padded for known in KNOWN)


# ── Deciding what to do ──

def review(items: list[dict], today: date):
    """Returns (changed fields for each service, lines for the changes list, items for a person to read)."""
    updates, changes, to_read = {}, [], []
    for item in sorted(items, key=lambda i: i["created"]):
        link = f"https://azure.microsoft.com/updates?id={item['id']}"
        note = {"title": clean(item["title"]), "link": link}
        stage, name = split_title(item["title"])

        if "Retirements" in (item.get("tags") or []):
            service, day = retired_service(item["title"]), retirement_date(item)
            if not service or not day:
                to_read.append({**note, "kind": "retirement"})
                continue
            status = "End of Life" if day < today else "Deprecated"
            if (service["status"], service.get("eolDate")) != (status, day.isoformat()):
                updates[service["name"]] = {"status": status, "eolDate": day.isoformat(),
                                         "sourceUrl": link, "checkedOn": today.isoformat()}
                changes.append({**note, "service": service["name"], "before": describe(service["status"], service.get("eolDate")),
                                "after": describe(status, day.isoformat())})
            else:
                updates.pop(service["name"], None)
                changes[:] = [c for c in changes if c["service"] != service["name"]]
        elif stage:
            service = CATALOG.get(key(name))
            if service and service["status"] == "Preview" and stage == "generally available":
                updates[service["name"]] = {"status": "GA", "gaDate": item["created"][:10],
                                         "sourceUrl": link, "checkedOn": today.isoformat()}
                changes.append({**note, "service": service["name"], "before": "Preview", "after": "Generally available"})
            elif not service and may_be_new_service(name):
                to_read.append({**note, "kind": "new"})
    latest = {c["service"]: c for c in changes}      # a later notice replaces an earlier one
    return updates, list(latest.values()), to_read


def describe(status: str, eol) -> str:
    return f"{status}, support ends {eol}" if eol else status


# ── Report ──

def safe(text: str) -> str:
    """Feed text is not ours: stop it from adding links, formatting or @mentions."""
    return re.sub(r"([\\`*_\[\]<>|#])", r"\\\1", text).replace("@", "@\u200b")


def report(changes: list[dict], to_read: list[dict]) -> str:
    lines = []
    if changes:
        lines += ["## Updated in the app", "", "| Service | Before | Now | Notice |", "|---|---|---|---|"]
        lines += [f"| {safe(c['service'])} | {c['before']} | {c['after']} | [Microsoft]({c['link']}) |" for c in changes]
        lines.append("")
    for kind, heading, text in (
        ("new", "Possible new services", "Not in the app yet. Add the ones you want to `azure-lifecycle/services.json`."),
        ("retirement", "Retirements to read", "These cover part of a service, a service not in the app, or give no exact date, so nothing was changed."),
    ):
        rows = [i for i in to_read if i["kind"] == kind]
        if rows:
            lines += [f"## {heading}", "", text, ""] + [f"- [ ] [{safe(i['title'])}]({i['link']})" for i in rows] + [""]
    return "\n".join(lines) or "Nothing new.\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="save nothing")
    parser.add_argument("--since", type=date.fromisoformat, help="look back to this date (YYYY-MM-DD)")
    parser.add_argument("--report", type=Path, help="write the report here if there is anything to tell")
    args = parser.parse_args()

    today = date.today()
    state = catalog.read(catalog.STATE_FILE)
    since = args.since or date.fromisoformat(state["lastChecked"]) - timedelta(days=OVERLAP_DAYS)
    seen = {} if args.since else state["seen"]

    items = fetch(since)
    fresh = [i for i in items if seen.get(i["id"]) != i["modified"]]
    updates, changes, to_read = review(fresh, today)

    text = report(changes, to_read)
    print(f"Read {len(items)} notices since {since}, {len(fresh)} of them new.\n\n{text}")
    if args.report and (changes or to_read):
        args.report.write_text(text, encoding="utf-8")
    if not args.dry_run:
        for service in SERVICES:
            service.update(updates.get(service["name"], {}))
        catalog.save(catalog.SERVICES_FILE, SERVICES)
        cutoff = (today - timedelta(days=KEEP_SEEN_DAYS)).isoformat()
        remembered = {**state["seen"], **{i["id"]: i["modified"] for i in items}}
        catalog.save(catalog.STATE_FILE, {"lastChecked": today.isoformat(),
                                          "seen": {k: v for k, v in sorted(remembered.items()) if v >= cutoff}})
        catalog.build()


if __name__ == "__main__":
    main()
