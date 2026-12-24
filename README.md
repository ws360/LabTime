# Azure Lifecycle Manager

A small Flask web app that tracks Azure services through their lifecycle: which are generally available, deprecated or at end of life, when support ends, and what to move to.

> **Check dates with Microsoft before acting on them.** The service list is entered by hand in `models/services.py`. It does not update itself from Azure. Every deprecated and end-of-life entry was checked on December 23, 2026, mostly against Microsoft pages. Most services listed as generally available, and all preview and launch dates, have **not** been checked.

## What it does

- **Dashboard:** totals, upcoming lifecycle events, services by category and risk distribution
- **Service catalog:** 150 services you can search, sort and filter by category, status and risk
- **Service details:** click a row for the replacement service, migration notes and steps
- **Timeline and alerts:** end-of-support dates in order, with the urgent ones flagged
- **Export:** the full list as a CSV file
- **Light and dark themes**

## Run it on Windows

You need Git and Python. Tested with Python 3.12. In PowerShell:

```powershell
cd "$HOME\Documents\GitHub"
git clone https://github.com/ws360/azure-lifecycle.git
cd "azure-lifecycle\Azure Technology\azure-lifecycle"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. Press **Ctrl+C** in PowerShell to stop the app.

After the first time, you only need:

```powershell
cd "$HOME\Documents\GitHub\azure-lifecycle\Azure Technology\azure-lifecycle"
.\.venv\Scripts\python.exe app.py
```

## How risk is worked out

| Risk | When |
|---|---|
| Critical | End of life, or deprecated with less than a year of support left |
| High | Deprecated, with a year or more left or no end date |
| Medium | Generally available, but a replacement is listed |
| Low | Everything else |

Days remaining are counted from today each time the page loads.

## Update the service list

Edit `Azure Technology/azure-lifecycle/models/services.py`, then restart the app. Each service has a name, category, description, status, dates, replacement, migration notes and steps. Dates use `YYYY-MM-DD`.

When you check a date, set `source_url` to the Microsoft page and `checked_on` to the day you checked. Both appear in the service's detail panel and the CSV export.

A service switches to `End of Life` on its own the day after its support date passes. Other status changes are up to you.

You can also change a status in the app, but that is not saved. It resets when you reload the page.

To check your edits, run this from the `azure-lifecycle` app folder:

```powershell
.\.venv\Scripts\python.exe -m unittest discover tests
```

## Settings

Optional environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `FLASK_HOST` | `127.0.0.1` | Address to listen on |
| `FLASK_PORT` | `5000` | Port |
| `FLASK_DEBUG` | `1` | Set to `0` to turn debug mode off |
| `SECRET_KEY` | Development key | Set your own if you host the app |

The defaults are for your own computer only. Before hosting it for others, turn debug mode off, set `SECRET_KEY` and use a production web server.

## Files

All under `Azure Technology/azure-lifecycle/`:

| Path | Contents |
|---|---|
| `app.py` | Starts the app |
| `config.py` | Settings |
| `models/services.py` | The service list |
| `routes/main.py` | Page, `/api/services` and `/api/export` |
| `tests/` | Checks for dates, statuses and duplicate names |
| `templates/`, `static/` | Page layout, styles and scripts |
