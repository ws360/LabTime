"""Applies the changes found by tools/check_updates.py on top of the hand-written service list.

They are kept in data/updates.json, so the weekly check never edits services.py.
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
UPDATES_FILE = DATA / "updates.json"
STATE_FILE = DATA / "check_state.json"

FIELDS = {"status": "status", "eolDate": "eol_date", "gaDate": "ga_date", "sourceUrl": "source_url", "checkedOn": "checked_on"}


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def apply_updates(services, updates=None):
    updates = read_json(UPDATES_FILE, {}) if updates is None else updates
    for service in services:
        change = updates.get(service.name)
        # An entry that you checked by hand more recently wins.
        if change and change["checkedOn"] >= (service.checked_on or ""):
            for key, attribute in FIELDS.items():
                if key in change:
                    setattr(service, attribute, change[key])
    return services


def last_checked():
    return read_json(STATE_FILE, {}).get("lastChecked")
