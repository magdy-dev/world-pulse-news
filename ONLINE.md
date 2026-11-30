# World Pulse is online 24/7 (free)

**Live site:** https://magdy-dev.github.io/world-pulse-news/
**Source repo:** https://github.com/magdy-dev/world-pulse-news (public)

The site runs on GitHub Pages and updates itself with GitHub Actions.
Both are free. Your computer can be off.

## Status

- Repository: public, default branch `main`.
- GitHub Pages: enabled from `main` / root, status `built`.
  Live checks after the v7 deploy confirm both `index.html` and
  `tech.html` serve the `?v=7` assets.
- Update workflow: `Update world news`, every 10 minutes.
  Verified with a manual run: completed successfully in 31 seconds.
  Updates are committed by `github-actions[bot]`.
- Two live pages: `/` (world) and `/tech.html` (24 world technology stories).
- Tested live: 60 stories, 12 sources, 61 images loaded, 0 browser errors.
- Language coverage: 60/60 world headlines and 24/24 technology headlines in
  EN, RU and AR. Tech summaries are 24/24 in RU and AR.
- RTL, light/dark theme and cross-tab language sync all work.
- Every card shows a one-line summary; publisher RSS text is used when available.
- Pages load `style.css?v=7`, `app.js?v=7` and their data file with the same
  version tag. Bump that number when changing front-end code so browsers pick
  it up without a manual cache clear.

## Cost and limits

- GitHub Pages: free for a public repository.
- GitHub Actions free tier: far more than ~4,300 short runs/month. This workflow
  uses about 10 minutes of run time per day.
- GitHub allows scheduled workflows at most **once every 5 minutes**. We use 10.
  Schedules can be delayed a few minutes when GitHub is busy.
- In a public repo, scheduled workflows pause after 60 days of no activity.
  Our own news commits count as activity, so this stays active.
- MyMemory translation uses GitHub's shared IP. Headlines are translated in
  batches. If the free daily quota is exhausted, the script stops politely and
  keeps the last fully translated stories, so RU/AR cards never drop back to
  English. Normal translation resumes automatically the next day.

## How it works

- `.github/workflows/update-news.yml` runs every 10 minutes.
- It runs `fetch_news.py`, then commits `data/news.json`, `data/news.js`,
  `data/tech.json`, `data/tech.js`, `data/images/` and `data/translations.db`.
- GitHub Pages publishes the updated files automatically.
- The page in your browser refreshes itself every minute.

## Useful commands

Run these inside `news-site` using `tools\gh.exe` (included, no install needed):

```bat
tools\gh.exe repo view --web
tools\gh.exe run list --workflow="Update world news"
tools\gh.exe run watch
```

To trigger an update right now:

```bat
tools\gh.exe workflow run update-news.yml
```

## Privacy

The public repo contains only the site, news headlines, downloaded news images
and a translation cache. No personal data, no PINs, no customer data.
The git author is a generic bot name.

## Change the update speed

Edit the `cron` line in `.github/workflows/update-news.yml`.
Example `*/5 * * * *` = every 5 minutes (GitHub's minimum). Then:

```bat
git add .github/workflows/update-news.yml
git commit -m "Faster news updates"
git push
```

## One-time setup notes (already done)

- GitHub CLI is the portable `tools/gh.exe` (winget install failed on this PC).
- `gh auth login --web` authorized GitHub CLI with scopes
  `gist, read:org, repo, workflow` (the `workflow` scope is required to push
  the Actions workflow file).
- `gh auth setup-git` connected local git to those credentials.
- The Pages site was enabled with the GitHub API:
  `gh api repos/magdy-dev/world-pulse-news/pages -X POST -f build_type=legacy
  -f source[branch]=main -f source[path]=/`.
