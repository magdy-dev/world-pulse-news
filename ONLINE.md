# Put World Pulse online 24/7 (free)

The site runs on **GitHub Pages** and updates itself with **GitHub Actions**.
Both are free. Your computer can be off.

## Cost and limits

- GitHub Pages: free for a public repository.
- GitHub Actions: free tier includes far more than ~4,300 short runs/month.
  This workflow uses about 10 minutes of run time per day.
- GitHub allows scheduled workflows at most **once every 5 minutes**. We use
  10 minutes. Schedules can be delayed a few minutes when GitHub is busy.
- In a public repo, scheduled workflows pause after 60 days of no activity.
  Our own news commits count as activity, so this stays active.

## One-time setup (about 5 minutes)

### Option A — automatic script

1. Double-click **`online_setup.bat`**. The free GitHub CLI is already
   included in `tools/gh.exe` — nothing to install.
2. `gh auth login` opens in the browser. Sign in to GitHub.
4. The script creates a public repo named `world-pulse-news`, pushes the site,
   and opens the Pages settings page.
5. In the browser choose:
   **Settings → Pages → Build and deployment → Source → Deploy from a branch →
   main / root → Save**.
6. After 1–2 minutes your site is at:
   `https://YOUR_GITHUB_NAME.github.io/world-pulse-news/`

### Option B — by hand

```bat
winget install --id GitHub.cli --source winget
gh auth login
cd "C:\Users\marko\OneDrive\Documents\Default Project\news-site"
git init -b main
git add .
git commit -m "Initial World Pulse site"
gh repo create world-pulse-news --public --source=. --remote=origin --push
```

Then do step 5 above.

## What happens after that

- `.github/workflows/update-news.yml` runs every 10 minutes.
- It runs `fetch_news.py`, then commits `data/news.json`, `data/news.js`,
  `data/images/` and `data/translations.db`.
- GitHub Pages publishes the updated files automatically.
- The page in your browser refreshes itself every minute.
- If the free translation service is busy on GitHub's shared IP, some headlines
  stay in their original language. The site still works; cached and native
  RU/AR headlines fill in over time.

## Useful commands

```bat
gh repo view --web                       :: open the repo
gh run list --workflow="Update world news"  :: check update runs
gh run watch                             :: watch the latest run
```

## Privacy

Use a **public** repo (free Pages). It contains only the site, news headlines,
downloaded news images and a translation cache. No personal data, no PINs, no
customer data. The git author is a generic bot name.

## Change the update speed

Edit the `cron` line in `.github/workflows/update-news.yml`.
Example `*/5 * * * *` = every 5 minutes (GitHub's minimum).
Then commit and push:

```bat
git add .github/workflows/update-news.yml
git commit -m "Faster news updates"
git push
```
