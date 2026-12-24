# Azure Lifecycle Manager

A small Flask web app that tracks Azure services through their lifecycle: which are generally available, deprecated or at end of life, when support ends, and what to move to.

> **Check dates with Microsoft before acting on them.** The service list is entered by hand in `models/services.py`. A weekly check adds retirement dates that Microsoft announces for whole services (see [Automatic updates](#automatic-updates)). Every deprecated and end-of-life entry, and every service added in the December 2026 expansion, was checked on December 23, 2026, mostly against Microsoft pages. Most of the original services listed as generally available, and most preview and launch dates, have **not** been checked. A blank launch date means it has not been looked up.

## What it does

- **Dashboard:** totals, upcoming lifecycle events, services by category and risk distribution
- **Service catalog:** 256 services you can search, sort and filter by category, status and risk
- **Service details:** click a row for the replacement service, migration notes and steps
- **Timeline and alerts:** end-of-support dates in order, with the urgent ones flagged
- **Export:** the full list as a CSV file
- **Light and dark themes**

## Run it on Windows

You need Git and Python. Tested with Python 3.12. In PowerShell:

```powershell
cd "$HOME\Documents\GitHub"
git clone https://github.com/ws360/azure-lifecycle.git
cd azure-lifecycle
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000. Press **Ctrl+C** in PowerShell to stop the app.

After the first time, you only need:

```powershell
cd "$HOME\Documents\GitHub\azure-lifecycle"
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

## Automatic updates

Every Monday at about 6:17 AM Central (7:17 AM in summer), a GitHub job reads Microsoft's [Azure Updates](https://azure.microsoft.com/updates) feed. It runs on GitHub, so your PC can be off.

| What Microsoft announces | What happens |
|---|---|
| A whole service in the list retires, with an exact date | Its status, date and source link change in the app |
| A retirement date in the list changes | The date changes in the app |
| A preview service in the list becomes generally available | Its status changes in the app |
| One feature, version or region retires, or no exact date is given | Listed in a GitHub issue for you to read |
| A service that is not in the list launches | Listed in the same issue, so you can decide whether to add it |

The job saves changes straight to `main`, in `data/updates.json`, after the tests pass. It never edits `services.py`. If nothing needs reading, it opens no issue.

**Get the latest on your PC:** double-click `start.bat`. It downloads the newest data, then starts the app. The dashboard shows the date of the last check.

**Run it now:** on GitHub, open **Actions**, choose **Check Microsoft for Azure updates**, then **Run workflow**. To preview from PowerShell without saving anything:

```powershell
.\.venv\Scripts\python.exe tools\check_updates.py --dry-run
```

**Undo a change:** correct the service in `services.py` and set its `checked_on` to today. The more recent check wins.

## Update the service list

Edit `models/services.py`, then restart the app. Each service has a name, category, description, status, dates, replacement, migration notes and steps. Dates use `YYYY-MM-DD`.

When you check a date, set `source_url` to the Microsoft page and `checked_on` to the day you checked. Both appear in the service's detail panel and the CSV export.

A service switches to `End of Life` on its own the day after its support date passes. Other status changes are up to you.

You can also change a status in the app, but that is not saved. It resets when you reload the page.

To check your edits, run this from the `azure-lifecycle` folder:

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

| Path | Contents |
|---|---|
| `app.py` | Starts the app |
| `config.py` | Settings |
| `models/services.py` | The service list |
| `data/` | Changes found by the weekly check, and when it last ran |
| `tools/check_updates.py` | The weekly check |
| `.github/workflows/` | The schedule for the weekly check |
| `start.bat` | Gets the latest data, then starts the app |
| `routes/main.py` | Page, `/api/services` and `/api/export` |
| `tests/` | Checks for dates, statuses and duplicate names |
| `templates/`, `static/` | Page layout, styles and scripts |
