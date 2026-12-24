# Azure Lifecycle Manager

A small Flask web app that tracks Azure services through their lifecycle: which are generally available, deprecated or at end of life, when support ends, and what to move to.

> **Check dates with Microsoft before acting on them.** The service list is entered by hand in `models/services.py`. It does not update itself from Azure.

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

Days remaining are counted from the date the app was started, so restart it to refresh them.

## Update the service list

Edit `Azure Technology/azure-lifecycle/models/services.py`, then restart the app. Each service has a name, category, description, status, dates, replacement, migration notes and steps. Dates use `YYYY-MM-DD`.

**Status is not automatic.** When a support date passes, change that service's status to `End of Life` yourself, or it keeps showing as `Deprecated` with negative days remaining.

You can also change a status in the app, but that is not saved. It resets when you reload the page.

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
| `templates/`, `static/` | Page layout, styles and scripts |
