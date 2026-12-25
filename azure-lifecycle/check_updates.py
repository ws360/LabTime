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
    if re.search(r"\bv?\d+(?:\.\d+)*$", name, re.I):      # "Azure Linux 4.0" is a version
        return False
    padded = f" {key(name)} "
    return not any(f" {known} " in padded for known in KNOWN)


# Microsoft's categories, most telling first: it also tags many services with broad ones, such as Internet of Things.
CATEGORIES = [("Databases", "Database"), ("Identity", "Identity"), ("Storage", "Storage"), ("Networking", "Networking"),
              ("Integration", "Integration"), ("AI + machine learning", "AI/ML"), ("Analytics", "Analytics"),
              ("Security", "Security"), ("DevOps", "DevOps"), ("Developer tools", "DevOps"),
              ("Management and governance", "Management"), ("Migration", "Management"), ("Compute", "Compute"),
              ("Containers", "Compute"), ("Virtual desktop infrastructure", "Compute"), ("Web", "Compute"),
              ("Mobile", "Compute"), ("Hybrid + multicloud", "Management"), ("Internet of Things", "IoT"), ("Media", "Media")]
AVAILABLE = r"(?:generally available|in (?:public )?preview|available(?: in (?:public )?preview)?)"


def summary(text: str, name: str) -> str:
    """The first sentence that says what the service is, without "is now generally available"."""
    text, who = clean(text), re.escape(name)
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        for lead in (rf"^(?:the )?{who},? (?:is )?now {AVAILABLE}\s*[,.:!]?\s*(?:(?:and|which|it) )?(?:is )?",
                     rf"^(?:we.re excited to announce|announcing|today we.re announcing) (?:the )?(?:public preview|general availability|preview) of {who}\s*[,.:!]?\s*",
                     rf"^{who} is "):
            sentence = re.sub(lead, "", sentence, flags=re.I)
        if len(sentence) >= 30:
            break
    if len(sentence) > 200:
        sentence = sentence[:200].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return sentence[:1].upper() + sentence[1:]


def draft_entry(item: dict, name: str, stage: str, today: date) -> dict:
    """What new_services.py puts in a pull request for a person to check."""
    given = item.get("productCategories") or []
    category = next((ours for theirs, ours in CATEGORIES if theirs in given), None)
    released = stage == "generally available"
    entry = {"name": name, "category": category or "Management",
             "description": summary(item.get("description"), name) or name,
             "status": "GA" if released else "Preview",
             "gaDate" if released else "previewDate": item["created"][:10],
             "sourceUrl": f"https://azure.microsoft.com/updates?id={item['id']}", "checkedOn": today.isoformat()}
    return {"entry": entry, "categoryFound": bool(category), "products": [clean(p) for p in item.get("products") or []]}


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
                to_read[:] = [i for i in to_read if key(i.get("name", "")) != key(name)]      # a later notice replaces an earlier one
                to_read.append({**note, "kind": "new", "name": name, "draft": draft_entry(item, name, stage, today)})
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
        ("new", "Possible new services", "Not in the app yet. The weekly check opens a pull request for each one."),
        ("retirement", "Retirements to read", "These cover part of a service, a service not in the app, or give no exact date, so nothing was changed."),
    ):
        rows = [i for i in to_read if i["kind"] == kind]
        if rows:
            lines += [f"## {heading}", "", text, ""] + [f"- [ ] [{safe(i['title'])}]({i['link']})" for i in rows] + [""]
    return "\n".join(lines) or "Nothing new.\n"


def typed_date(text: str) -> date:
    """A date as people type it: 2026-11-01, 2026-11-1, 11/1/2026 or Nov 1, 2026."""
    text = text.strip(" `'\"")
    if m := re.fullmatch(r"(20\d\d)[-/.](\d{1,2})[-/.](\d{1,2})", text):
        year, month, day = m.groups()
    elif m := re.fullmatch(r"(\d{1,2})[-/.](\d{1,2})[-/.](20\d\d)", text):      # US order: month first
        month, day, year = m.groups()
    elif found := find_dates(text):
        return check_past(found[0])
    else:
        raise argparse.ArgumentTypeError(f"can't read the date {text!r}. Type it like 2026-11-01")
    try:
        return check_past(date(int(year), int(month), int(day)))
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} isn't a real date. Type it as year-month-day, like 2026-11-01") from None


def check_past(day: date) -> date:
    if day > date.today():
        raise argparse.ArgumentTypeError(f"{day} is in the future")
    return day


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="save nothing")
    parser.add_argument("--since", type=typed_date, help="look back to this date, such as 2026-11-01")
    parser.add_argument("--drafts", type=Path, help="write possible new services here, for new_services.py")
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
    new = [i for i in to_read if i["kind"] == "new"]
    for i in new:
        print(json.dumps(i["draft"]["entry"], indent=1, ensure_ascii=False))
    if args.drafts:      # they get pull requests, so they stay out of the report
        args.drafts.write_text(json.dumps([i["draft"] for i in new], ensure_ascii=False), encoding="utf-8")
        to_read = [i for i in to_read if i["kind"] != "new"]
    if args.report and (changes or to_read):
        args.report.write_text(report(changes, to_read), encoding="utf-8")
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
