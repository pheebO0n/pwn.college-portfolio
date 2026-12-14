# pwn.college Progress Portfolio

Live dashboard: https://pheebO0n.github.io/pwn.college-portfolio/

Automated progress tracker for my [ureika2718](https://pwn.college) journey.

## What this is

- `sync_progress.py` — fetches my solved challenges via the pwn.college API (using `pypwncollege`)
- `progress.json` — generated data file, updated daily by GitHub Actions
- `index.html` — static dashboard rendering progress by dojo and module
- `.github/workflows/sync-progress.yml` — runs the sync on a schedule

## Setup

- Repository secrets: `PWN_EMAIL`, `PWN_PASSWORD`
- GitHub Pages: deployed from `main` branch, root folder
