# World Pulse — self-updating news site

A news website that checks important world news by itself and shows it in
**English, Russian and Arabic** (Arabic layout is right-to-left). No API keys,
no paid services, no clicking.

**Live 24/7 (free):** https://magdy-dev.github.io/world-pulse-news/
It updates on GitHub every 10 minutes, even when your computer is off.
See `ONLINE.md` for details.

The steps below are only for running an extra copy on your own computer.

## Start it locally (optional)

Double-click **`start_news.bat`**.

It opens `http://localhost:8765` in your browser and starts two background
processes:

| Process | What it does |
| --- | --- |
| `auto_update.py` | fetches news every 10 minutes, forever |
| `python -m http.server` | serves the site locally |

You can close the black window. The site keeps updating in the background.

To stop it later: open Task Manager → Details → end `pythonw.exe` processes, or
restart the PC (nothing is installed system-wide).

## What it shows

- Two pages: `index.html` (world news) and `tech.html` (dedicated technology page).
- Top story + live ticker + card grid, each card with a one-line summary.
- **Importance score** (0–100): breaking keywords, trusted sources, freshness,
  and how many outlets report the same story.
- Filter by category, search, sort by importance or date.
- Language buttons EN / RU / AR. Your choice is remembered.
- Automatic refresh in the browser every minute; re-renders only when new data
  arrives.

## Files

| File | Purpose |
| --- | --- |
| `index.html`, `tech.html`, `style.css`, `app.js` | the two pages and the site code |
| `fetch_news.py` | gets news + translations, writes `data/news.json` and `data/tech.json` |
| `auto_update.py` | loops forever |
| `start_news.bat` | one-click launcher |
| `data/news.json` | current news (what the site reads) |
| `data/news.js`, `data/tech.js` | inline copies for double-click opening (`file://`) |
| `data/tech.json` | dedicated world technology feed (24 stories) |
| `data/translations.db` | translation cache (saves free quota) |
| `data/fetch.log` | what happened during updates |

## Sources (free, no key, no Google)

- **Direct publisher RSS**: BBC (EN/AR), CNN (EN/AR), New York Times, Guardian,
  Al Jazeera, NPR, France 24 (EN/AR), CNBC, ScienceDaily, TASS, RT Russian,
  Kommersant, UN News Arabic. English, Russian and Arabic feeds.
- **MyMemory** — free translation of headlines and one-line summaries, cached
  in SQLite. Headlines are sent in small batches so all 60 stories can appear
  in EN, RU and AR. Native Arabic and Russian titles are kept as-is.
- When the free daily quota is reached, the script politely stops translating
  and keeps the last fully translated stories, so cards never flip back to
  English in the RU/AR layout. Normal translation resumes the next day.
- **Images are downloaded into `data/images/`** — photos load locally and
  do not depend on a publisher's hotlink rules. Stories without a feed photo
  get a local category artwork card instead of a broken image.

The "Read full story" link always goes to the original publisher.

## Settings

Edit `fetch_news.py` top constants, or set environment variables before running:

| Variable | Default | Meaning |
| --- | --- | --- |
| `NEWS_FETCH_MINUTES` | 10 | how often to check for news |
| `NEWS_MAX_ARTICLES` | 60 | articles kept on the site |
| `NEWS_TRANSLATE_COUNT` | 40 | new translations per language pair per run (cached ones are free) |
| `NEWS_SUMMARY_TRANSLATE_COUNT` | 12 | new summary translations per pair per run |
| `NEWS_MIN_TECH` | 12 | minimum tech stories kept in the main feed |
| `NEWS_TECH_COUNT` | 24 | stories on the technology page |
| `NEWS_TECH_IMAGES` | 8 | tech stories that get a preview image |
| `NEWS_IMAGE_COUNT` | 20 | top stories that get a preview image |

Example (in Command Prompt):

```bat
set NEWS_FETCH_MINUTES=5
pythonw auto_update.py
```

## Manual update / troubleshooting

```bat
python fetch_news.py
type data\fetch.log
```

If a feed fails, the script retries automatically and keeps the previous news
if nothing comes back — the site never goes blank.

Also works by double-clicking `index.html`, but then use the **Refresh now**
button only when a local server is running (fetcher still updates the file).
