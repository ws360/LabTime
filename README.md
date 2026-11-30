<p align="center"><img src="assets/labtime-logo.svg" alt="LabTime" width="320"></p>

# LabTime Docs

Runbooks and fixes from the LabTime lab (EVE-NG Pro on bare metal): searchable guides with copy-ready commands.

- **Live site:** published from this repo to GitHub Pages by `.github/workflows/pages.yml` (read-only).
- **Editable copy:** the same page runs as a Claude artifact, where docs are written and published in the browser editor.

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | The whole site: library, doc view, editor. One self-contained page. |
| `content/*.md` | One guide per file. The file name is the doc's address (`#doc-<name>`). |
| `content/docs.json` | Generated from `content/*.md`. The page reads it when it runs outside claude.ai. |
| `tools/build_docs.py` | Builds `content/docs.json`. The Pages workflow runs it on every push. |
| `scripts/fix-localstack-images.sh` | Rebuilds LocalStack images so they start as EVE-NG Pro Docker nodes. |
| `assets/` | LabTime icon and logo (SVG, 512px PNG). |
| `labtime-1.png` | Illustration in the library's green band. |

## Add a guide

1. Create `content/<short-name>.md` (lowercase letters, digits, hyphens):

   ```markdown
   ---
   title: Running LocalStack on EVE-NG Pro (Docker nodes)
   section: EVE-NG        # group heading in the library
   category: LocalStack   # tab in the library
   tags: [localstack, docker]
   summary: One line shown in the library.
   created: 2026-11-30T07:20:00Z
   updated: 2026-11-30T08:05:00Z
   ---

   ## First section
   ...
   ```

2. Optional local check: `python3 tools/build_docs.py`, then serve the folder (`python3 -m http.server`) and open http://localhost:8000.
3. Commit and push to `main`. The workflow rebuilds `docs.json` and redeploys the site.

A guide written in the Claude editor can be moved here with **Copy as Markdown**: paste it into a new file, move the `# Title` line into the front matter, and add the other fields.

## Enable GitHub Pages (one time)

Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**. The site then publishes at `https://ws360.github.io/LabTime/`.

## Secrets

This repo is public. Never commit a LocalStack auth token or any other credential: the guides and script use the placeholder `ls-YOUR-TOKEN`, and the script takes the real token as a command-line argument.
