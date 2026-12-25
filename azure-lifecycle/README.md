# Microsoft Azure Lifecycle Manager

`azure@d'Forge:~#`

**Which Azure services are current, which are retiring, when support ends and what to move to.** A single-page web app, shown on the site at [d'Forge / Microsoft Azure Lifecycle Manager](https://labtime.workstation360.net/#doc-azure-lifecycle) and on its own at [Technology Lifecycle](https://technology-lifecycle.workstation360.net/).

> **Moved from `ws360/azure-lifecycle`.** The original was a Python (Flask) app that ran on your own PC. This version runs in the browser with nothing to install. The original repo's commit history was merged into LabTime.

## Files

| Path | Contents |
|---|---|
| [`azure-lifecycle.html`](../azure-lifecycle.html) | The app, with its own copy of the data. It also works offline: download it and open it in a browser. |
| `azure-lifecycle/services.json` | The service list. **Edit this one.** |
| `azure-lifecycle/catalog.py` | Checks `services.json` for mistakes and puts it into the app |
| `azure-lifecycle/check_updates.py` | The weekly check of Microsoft's feed |
| `azure-lifecycle/new_services.py` | Opens a pull request for each possible new service |
| `azure-lifecycle/check_state.json` | When the feed was last read |
| `azure-lifecycle/test_azure_lifecycle.py` | Tests |
| `content/azure-lifecycle-*.md` | The guide pages on the site |

The scripts use only the Python standard library.

## Change a service

1. Edit `azure-lifecycle/services.json`. Dates look like `2028-09-30`, and status is `GA`, `Preview`, `Deprecated` or `End of Life`.
2. Set `sourceUrl` to the Microsoft page and `checkedOn` to today.
3. Run these from the repo root, then commit both changed files:

   ```
   python3 azure-lifecycle/catalog.py
   python3 -m unittest discover azure-lifecycle
   ```

A service changes to "Support ended" by itself the day after its date. Risk levels and days left are worked out when the page opens.

## Copy in Technology Lifecycle

[`sync-lifecycle.yml`](../.github/workflows/sync-lifecycle.yml) copies the app and its guides to [ws360/Technology-Lifecycle](https://github.com/ws360/Technology-Lifecycle) whenever they change. Edit them here, not there.

## Weekly check

[`check-azure-updates.yml`](../.github/workflows/check-azure-updates.yml) runs on Mondays at 12:17 UTC: 6:17 AM Central, 7:17 AM in summer. To run it by hand, open **Actions → Check Microsoft for Azure updates → Run workflow**.

| What Microsoft announces | What happens |
|---|---|
| A whole service in the list retires, with an exact date | The app updates |
| A retirement date in the list changes | The app updates |
| A preview service in the list becomes generally available | The app updates |
| One feature, version or region retires, or no exact date is given | Listed in an issue to read |
| A service that is not in the list launches or enters preview | A pull request with a draft entry. Merge it to add the service, or close it if it's only a feature |

**New services need one setting:** in LabTime, **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests**. While it's off, they are listed in the issue instead.

When a change to `services.json` is merged, the workflow puts it in the app and republishes the site.

To look further back, enter a date such as `2026-11-01` when you run the workflow by hand.

Preview what it would do, without saving: `python3 azure-lifecycle/check_updates.py --dry-run`
