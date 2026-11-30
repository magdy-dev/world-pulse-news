#!/usr/bin/env python3
"""
Fetch important world news for the local news site.

NO GOOGLE SERVICES. Free sources only:
  - Direct publisher RSS feeds (EN / RU / AR): BBC, CNN, NYT, Guardian,
    Al Jazeera, NPR, France 24, CNBC, ScienceDaily, TASS, RT, Kommersant, UN.
  - MyMemory translation API (free, no key) — cached in SQLite.
  - Images are downloaded into data/images/ so they always load locally.

Writes data/news.json + data/news.js, which the site reads automatically.
Only Python standard library is used. No pip install needed.
"""

import hashlib
import html
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
DATA_FILE = os.path.join(DATA_DIR, "news.json")
JS_FILE = os.path.join(DATA_DIR, "news.js")
TECH_FILE = os.path.join(DATA_DIR, "tech.json")
TECH_JS_FILE = os.path.join(DATA_DIR, "tech.js")
DB_FILE = os.path.join(DATA_DIR, "translations.db")
LOG_FILE = os.path.join(DATA_DIR, "fetch.log")

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
MEDIA_NS = {"m": "http://search.yahoo.com/mrss/"}

# (name, url, language, default category)
FEEDS = [
    ("BBC World",      "https://feeds.bbci.co.uk/news/world/rss.xml",        "en", "world"),
    ("BBC Business",   "https://feeds.bbci.co.uk/news/business/rss.xml",     "en", "economy"),
    ("BBC Tech",       "https://feeds.bbci.co.uk/news/technology/rss.xml",   "en", "tech"),
    ("Guardian",       "https://www.theguardian.com/world/rss",              "en", "world"),
    ("Al Jazeera",     "https://www.aljazeera.com/xml/rss/all.xml",          "en", "world"),
    ("NPR",            "https://feeds.npr.org/1004/rss.xml",                 "en", "world"),
    ("France 24",      "https://www.france24.com/en/rss",                    "en", "world"),
    ("CNN",            "http://rss.cnn.com/rss/edition_world.rss",           "en", "world"),
    ("NYT World",      "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "en", "world"),
    ("CNBC",           "https://www.cnbc.com/id/100003114/device/rss/rss.html", "en", "economy"),
    ("ScienceDaily",   "https://www.sciencedaily.com/rss/all.xml",           "en", "tech"),
    ("TASS",           "https://tass.ru/rss/v2.xml",                         "ru", "world"),
    ("RT Russian",     "https://russian.rt.com/rss/news",                    "ru", "world"),
    ("Kommersant",     "https://www.kommersant.ru/RSS/news.xml",             "ru", "economy"),
    ("BBC Arabic",     "https://feeds.bbci.co.uk/arabic/rss.xml",            "ar", "world"),
    ("CNN Arabic",     "https://arabic.cnn.com/rss",                         "ar", "world"),
    ("France 24 AR",   "https://www.france24.com/ar/rss",                    "ar", "world"),
    ("UN News Arabic", "https://news.un.org/feed/subscribe/ar/news/all/rss.xml", "ar", "world"),
]

MAX_ARTICLES = int(os.environ.get("NEWS_MAX_ARTICLES", "60"))
TRANSLATE_COUNT = int(os.environ.get("NEWS_TRANSLATE_COUNT", "40"))
SUMMARY_TRANSLATE_COUNT = int(os.environ.get("NEWS_SUMMARY_TRANSLATE_COUNT", "12"))
IMAGE_COUNT = int(os.environ.get("NEWS_IMAGE_COUNT", "20"))
MIN_TECH = int(os.environ.get("NEWS_MIN_TECH", "12"))
TECH_COUNT = int(os.environ.get("NEWS_TECH_COUNT", "24"))
TECH_IMAGES = int(os.environ.get("NEWS_TECH_IMAGES", "8"))
FETCH_MINUTES = int(os.environ.get("NEWS_FETCH_MINUTES", "10"))

CATEGORIES = [
    ("war", ["war", "attack", "military", "troops", "missile", "conflict", "strike", "army", "nato", "ukraine", "gaza", "israel", "iran", "война", "удар", "армия", "حرب", "هجوم", "جيش"]),
    ("economy", ["economy", "market", "stock", "inflation", "oil", "price", "trade", "bank", "dollar", "gold", "crash", "jobs", "tariff", "business", "экономика", "рынок", "инфляция", "нефть", "اقتصاد", "سوق", "تضخم", "نفط"]),
    ("tech", ["ai", "artificial intelligence", "technology", "chip", "microsoft", "openai", "apple", "cyber", "space", "nasa", "science", "искусственный интеллект", "технологии", "чип", "تقنية", "ذكاء اصطناعي", "علوم"]),
    ("politics", ["election", "president", "government", "minister", "parliament", "court", "law", "vote", "policy", "sanction", "выборы", "президент", "правительство", "انتخابات", "رئيس", "حكومة"]),
    ("climate", ["climate", "earthquake", "flood", "storm", "fire", "hurricane", "temperature", "drought", "disaster", "землетрясение", "наводнение", "климат", "زلزال", "فيضان", "مناخ"]),
    ("society", ["health", "school", "hospital", "police", "sport", "football", "festival", "culture", "здоровье", "школа", "спорт", "صحة", "مدرسة", "رياضة"]),
]

IMPORTANT_WORDS = {
    "breaking": 14, "urgent": 12, "war": 12, "attack": 11, "killed": 10,
    "dead": 9, "crisis": 10, "president": 8, "prime minister": 8,
    "election": 8, "earthquake": 9, "crash": 8, "collapse": 8,
    "sanction": 7, "missile": 9, "nuclear": 10, "recession": 8,
    "inflation": 6, "oil": 5, "artificial intelligence": 6,
    "climate": 5, "flood": 6, "protest": 5, "record": 4,
    "global": 4, "world": 3, "first": 3, "major": 3,
    "война": 12, "удар": 9, "кризис": 10, "президент": 8, "выборы": 8,
    "حرب": 12, "هجوم": 11, "أزمة": 10, "رئيس": 8, "انتخابات": 8, "زلزال": 9,
}

TRUSTED_SOURCES = {
    "bbc": 11, "cnn": 8, "new york times": 9, "the guardian": 8,
    "al jazeera": 10, "npr": 8, "france 24": 8, "reuters": 12,
    "associated press": 12, "cnbc": 7, "science daily": 6,
    "tass": 6, "тасс": 6, "rt": 5, "kommersant": 6, "un news": 8,
    "коммерсантъ": 6, "بي بي سي": 8, "الجزيرة": 10,
}

STOP_WORDS = set("""a an the and or but if in on at to for of from by with as is are was were be been
this that these those it its his her their our your we you they he she i not no new news about after
before over under into out up down more most less than says said say will would could should has have
had do does did в на и а или но к у о об от до по за при из что это для с во не да был была были
في على من إلى عن مع أو لا كان كانت هذا هذه ذلك بين بعد قبل أكثر جديد""".split())


def log(message):
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    print(line, flush=True)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        if os.path.getsize(LOG_FILE) > 200_000:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                lines = f.readlines()
            with open(LOG_FILE, "w", encoding="utf-8") as f:
                f.writelines(lines[-500:])
    except Exception:
        pass


def get_bytes(url, timeout=15):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def get_text(url, timeout=15):
    return get_bytes(url, timeout).decode("utf-8", "replace")


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(text or "")).strip()


def parse_date(value):
    value = clean(value)
    try:
        return parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
    except Exception:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc).isoformat()
        except Exception:
            return datetime.now(timezone.utc).isoformat()


def first_image(item):
    """Find an image in a feed item (media namespaces, enclosure, description)."""
    for tag in ("m:content", "m:thumbnail", "enclosure"):
        element = item.find(tag, MEDIA_NS) if ":" in tag else item.find(tag)
        if element is not None:
            url = element.get("url") or element.get("src") or ""
            if url.startswith(("http://", "https://")):
                return url
    description = item.findtext("description") or ""
    match = re.search(r'<img[^>]+(?:src|data-src)=["\']([^"\']+)["\']', html.unescape(description), re.I)
    if match and match.group(1).startswith(("http://", "https://")):
        return match.group(1)
    return ""


def first_summary(item, title="", source=""):
    """A short, plain-text one-line summary taken from the RSS description."""
    raw = item.findtext("description") or ""
    if not raw:
        raw = item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
    text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = clean(html.unescape(text))
    text = re.sub(r"^(?:read more|continue reading|full story)\s*[:\-–]\s*", "", text, flags=re.I)
    if len(text) > 150:
        cut = text[:150].rsplit(" ", 1)[0]
        text = cut.rstrip(" ,;:") + "…"
    if not text or text.lower() == title.lower():
        text = f"Report from {source}."
    return text[:180]


def parse_rss(name, url, lang, default_category):
    root = ET.fromstring(get_text(url))
    result = []
    for item in root.findall(".//item"):
        title = clean(item.findtext("title"))
        link = clean(item.findtext("link"))
        if not title or not link.startswith(("http://", "https://")):
            continue
        source_el = item.find("source")
        source = clean(source_el.text) if source_el is not None and source_el.text else name
        source_url = source_el.get("url", "") if source_el is not None else ""
        domain = urllib.parse.urlparse(source_url).netloc.replace("www.", "") if source_url else ""
        if not domain:
            domain = urllib.parse.urlparse(link).netloc.replace("www.", "")
        result.append({
            "title": title, "url": link, "source": source or name, "domain": domain,
            "summary": first_summary(item, title, source or name),
            "date": parse_date(item.findtext("pubDate") or item.findtext("{http://purl.org/dc/elements/1.1/}date")),
            "lang": lang, "default_category": default_category,
            "image_url": first_image(item), "country": {"en": "World", "ru": "Russia", "ar": "Arab world"}[lang],
        })
    return result


def score_article(article, source_counts):
    lower = article["title"].lower()
    score = 22
    for word, points in IMPORTANT_WORDS.items():
        if word.lower() in lower:
            score += points
    src = article["source"].lower()
    for trusted, points in TRUSTED_SOURCES.items():
        if trusted in src:
            score += points
            break
    score += min(source_counts.get(story_key(article["title"]), 1) - 1, 3) * 4
    try:
        hours = (datetime.now(timezone.utc) - datetime.fromisoformat(article["date"])).total_seconds() / 3600
        if hours < 3:
            score += 8
        elif hours < 12:
            score += 4
        elif hours > 48:
            score -= 6
    except Exception:
        pass
    return max(1, min(score, 100))


def keyword_hit(lower, word):
    # Short words like "ai" must not match inside "Spain" or "said".
    if word.isascii():
        return re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", lower) is not None
    return word in lower


def categorize(article):
    lower = article["title"].lower()
    counts = []
    for name, words in CATEGORIES:
        hits = sum(1 for word in words if keyword_hit(lower, word))
        if article.get("default_category") == name:
            hits += 2  # tech/business feeds are strong signals
        counts.append((hits, name))
    best_count, best_name = max(counts)
    return best_name if best_count else article["default_category"]


def story_key(title):
    words = [w for w in re.sub(r"[^\w ]", " ", title.lower(), flags=re.UNICODE).split() if w not in STOP_WORDS]
    return " ".join(words[:8])


def db():
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.execute("CREATE TABLE IF NOT EXISTS t (txt TEXT, sl TEXT, tl TEXT, result TEXT, ts INTEGER, PRIMARY KEY(txt, sl, tl))")
    conn.execute("CREATE TABLE IF NOT EXISTS quota (day TEXT PRIMARY KEY, done INTEGER)")
    return conn


BATCH_SEP = " ||| "


def cached_translation(text, source_lang, target_lang, conn):
    row = conn.execute("SELECT result FROM t WHERE txt=? AND sl=? AND tl=?", (text, source_lang, target_lang)).fetchone()
    return row[0] if row and row[0] else ""


def translate_batch(texts, source_lang, target_lang, conn, quota_done, limit=None):
    """Translate several headlines in one MyMemory request (saves free quota).

    MyMemory keeps the ' ||| ' separator, so we can split the answer back into
    individual headlines. Results are cached in SQLite.
    """
    if not texts or source_lang == target_lang or quota_done[0]:
        return {}
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if conn.execute("SELECT done FROM quota WHERE day=?", (today,)).fetchone():
        quota_done[0] = True
        return {}

    results = {}
    todo = []
    for text in texts:
        text = (text or "").strip()
        if not text or len(text) > 400:
            continue
        cached = cached_translation(text, source_lang, target_lang, conn)
        if cached:
            results[text] = cached
        else:
            todo.append(text)

    if limit is not None:  # only NEW translations count toward the per-run limit
        todo = todo[:limit]

    batches = []
    current, size = [], 0
    for text in todo:
        extra = len(text) + len(BATCH_SEP)
        if current and size + extra > 420:
            batches.append(current)
            current, size = [], 0
        current.append(text)
        size += extra
    if current:
        batches.append(current)

    for batch in batches:
        try:
            url = "https://api.mymemory.translated.net/get?" + urllib.parse.urlencode({
                "q": BATCH_SEP.join(batch), "langpair": f"{source_lang}|{target_lang}",
            })
            payload = json.loads(get_text(url, timeout=20))
            status = payload.get("responseStatus")
            details = str(payload.get("responseDetails", "")).lower()
            if payload.get("quotaFinished") or status == 403 or "quota" in details:
                quota_done[0] = True
                conn.execute("INSERT OR REPLACE INTO quota VALUES (?,1)", (today,))
                conn.commit()
                log("  MyMemory daily quota reached — resuming tomorrow with cache.")
                break
            if status != 200:
                continue
            translated = clean(payload.get("responseData", {}).get("translatedText", ""))
            parts = [clean(part) for part in translated.split(BATCH_SEP)]
            if len(parts) != len(batch):
                log(f"  batch split mismatch ({source_lang}->{target_lang}): {len(parts)}/{len(batch)}")
                continue
            for source, target in zip(batch, parts):
                if target and target.lower() != source.lower():
                    results[source] = target
                    conn.execute("INSERT OR REPLACE INTO t VALUES (?,?,?,?,?)",
                                 (source, source_lang, target_lang, target, int(time.time())))
            conn.commit()
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                # Free API rate limit: stop this run politely, keep the cache,
                # and let the next scheduled run fill the gaps.
                quota_done[0] = True
                log("  MyMemory rate limit (429) — stopping translation this run; cached data keeps the site working.")
                break
            log(f"  translation error ({source_lang}->{target_lang}): {str(exc)[:100]}")
        except Exception as exc:
            log(f"  translation error ({source_lang}->{target_lang}): {str(exc)[:100]}")
        time.sleep(1.2)
    return results


def save_image(article_id, url):
    """Download preview image once, serve it locally forever."""
    os.makedirs(IMG_DIR, exist_ok=True)
    for ext in (".jpg", ".png", ".webp"):
        existing = os.path.join(IMG_DIR, article_id + ext)
        if os.path.exists(existing) and os.path.getsize(existing) > 1000:
            return "data/images/" + os.path.basename(existing)
    if not url:
        return ""
    try:
        raw = get_bytes(url, timeout=12)
        if len(raw) < 1000 or len(raw) > 5_000_000:
            return ""
        header = raw[:16]
        if header[:3] == b"\xff\xd8\xff":
            ext = ".jpg"
        elif header[:8] == b"\x89PNG\r\n\x1a\n":
            ext = ".png"
        elif raw[8:12] == b"WEBP":
            ext = ".webp"
        else:
            return ""
        path = os.path.join(IMG_DIR, article_id + ext)
        with open(path, "wb") as f:
            f.write(raw)
        return "data/images/" + os.path.basename(path)
    except Exception:
        return ""


PLACEHOLDER_COLORS = {
    "world": ("#164e63", "#0f2027", "WORLD"),
    "war": ("#7f1d1d", "#1a0f14", "CONFLICT"),
    "economy": ("#7c4a03", "#1a150c", "ECONOMY"),
    "tech": ("#1e3a8a", "#0d1424", "TECH"),
    "politics": ("#581c87", "#150f22", "POLITICS"),
    "climate": ("#065f46", "#0b1a16", "CLIMATE"),
    "society": ("#831843", "#1a0f16", "SOCIETY"),
}


def ensure_placeholders():
    """Local category artwork for stories whose feed has no photo."""
    os.makedirs(IMG_DIR, exist_ok=True)
    for name, (first, second, label) in PLACEHOLDER_COLORS.items():
        path = os.path.join(IMG_DIR, f"placeholder_{name}.svg")
        if os.path.exists(path):
            continue
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="320" viewBox="0 0 600 320">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{first}"/><stop offset="1" stop-color="{second}"/></linearGradient>
<pattern id="p" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#ffffff" opacity="0.10"/></pattern></defs>
<rect width="600" height="320" fill="url(#g)"/><rect width="600" height="320" fill="url(#p)"/>
<circle cx="500" cy="60" r="150" fill="#ffffff" opacity="0.035"/><circle cx="90" cy="290" r="110" fill="#ffffff" opacity="0.035"/>
<rect x="0" y="0" width="7" height="320" fill="{first}"/>
<text x="32" y="205" font-family="Arial,sans-serif" font-size="58" font-weight="800" fill="#ffffff" opacity="0.16" letter-spacing="4">{label}</text>
<text x="34" y="242" font-family="monospace" font-size="14" fill="#ffffff" opacity="0.35">WORLD PULSE / {label}</text></svg>'''
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)


def load_existing():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"updated_at": None, "articles": []}


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    ensure_placeholders()
    conn = db()
    log("Fetching news from publisher RSS feeds (no Google)...")

    raw = []
    errors = 0
    for feed in FEEDS:
        try:
            items = parse_rss(*feed)
            log(f"  {feed[0]:16} {len(items):3} articles")
            raw.extend(items)
        except Exception as exc:
            errors += 1
            log(f"  {feed[0]:16} FAILED: {str(exc)[:90]}")
        time.sleep(0.2)

    if not raw:
        log("No new data. Keeping previous news.json.")
        conn.close()
        return 1

    source_counts = {}
    for item in raw:
        key = story_key(item["title"])
        source_counts[key] = source_counts.get(key, 0) + 1

    best = {}
    for item in raw:
        title = item["title"]
        if len(title) < 15:
            continue
        key = story_key(title)
        score = score_article(item, source_counts)
        current = best.get(key)
        if current is None or score > current["_score"] or (score == current["_score"] and item["image_url"] and not current["image_url"]):
            best[key] = {
                "_score": score,
                "title": title,
                "title_en": title if item["lang"] == "en" else "",
                "title_ru": title if item["lang"] == "ru" else "",
                "title_ar": title if item["lang"] == "ar" else "",
                "summary": item.get("summary", ""),
                "summary_en": item.get("summary", "") if item["lang"] == "en" else "",
                "summary_ru": item.get("summary", "") if item["lang"] == "ru" else "",
                "summary_ar": item.get("summary", "") if item["lang"] == "ar" else "",
                "url": item["url"],
                "image": "",
                "image_url": item["image_url"],
                "domain": item["domain"] or item["source"],
                "source": item["source"],
                "country": item["country"],
                "language": item["lang"],
                "date": item["date"],
                "category": categorize(item),
                "score": score,
                "sources": source_counts.get(key, 1),
            }

    ranked = sorted(best.values(), key=lambda a: (a["score"], a["date"]), reverse=True)
    articles = ranked[:MAX_ARTICLES]

    # Remember the last fully-translated dataset. If the free translation
    # quota is exhausted, incomplete new stories are swapped for older ones
    # that already have EN/RU/AR — the site never shows untranslated cards.
    previous_articles = []
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                previous_articles = json.load(f).get("articles", [])
        except Exception:
            previous_articles = []
    raw_summaries = {item["url"]: item.get("summary", "") for item in raw}

    def default_from_source(source):
        name = (source or "").lower()
        if "tech" in name or "science" in name:
            return "tech"
        if "business" in name or "cnbc" in name or "kommersant" in name:
            return "economy"
        return "world"

    prev_pool = []
    for old in previous_articles:
        if not all(old.get(f"title_{x}") for x in ("en", "ru", "ar")):
            continue
        item = dict(old)
        item["default_category"] = default_from_source(item.get("source", ""))
        item["language"] = item.get("language", "en")
        item["category"] = categorize(item)
        prev_pool.append(item)

    # Keep the technology page useful: guarantee a minimum number of tech stories.
    have_tech = sum(1 for a in articles if a["category"] == "tech")
    if have_tech < MIN_TECH:
        chosen = {a["url"] for a in articles}
        extra = [a for a in ranked if a["category"] == "tech" and a["url"] not in chosen][:MIN_TECH - have_tech]
        articles = sorted(articles + extra, key=lambda a: (a["score"], a["date"]), reverse=True)[:MAX_ARTICLES]

    def complete(article):
        return all(article.get(f"title_{x}") for x in ("en", "ru", "ar"))

    for index, article in enumerate(articles):
        article["id"] = hashlib.md5(article["url"].encode("utf-8")).hexdigest()[:12]

    # Free translation: batch headlines so every story can appear in EN/RU/AR.
    # Native titles are kept as-is; only missing languages are requested.
    quota_done = [False]
    translated = 0
    by_pair = {}
    for article in articles:
        src = article["language"]
        for target in ("en", "ru", "ar"):
            if target == src or article[f"title_{target}"]:
                continue
            text = article["title"]
            if 15 <= len(text) <= 400:
                by_pair.setdefault((src, target), []).append(text)
    for (src, target), texts in by_pair.items():
        if quota_done[0]:
            break
        mapping = translate_batch(texts, src, target, conn, quota_done, limit=TRANSLATE_COUNT)
        for article in articles:
            if article["language"] == src and article["title"] in mapping and not article[f"title_{target}"]:
                article[f"title_{target}"] = mapping[article["title"]]
                translated += 1

    # One-line summaries get the same free batched translation as headlines.
    summary_pairs = {}
    for article in articles:
        src = article["language"]
        text = article.get("summary") or ""
        if len(text) < 15 or len(text) > 380:
            continue
        for target in ("en", "ru", "ar"):
            if target == src or article[f"summary_{target}"]:
                continue
            summary_pairs.setdefault((src, target), []).append(text)
    for (src, target), texts in summary_pairs.items():
        if quota_done[0]:
            break
        mapping = translate_batch(texts, src, target, conn, quota_done, limit=SUMMARY_TRANSLATE_COUNT)
        for article in articles:
            text = article.get("summary") or ""
            if article["language"] == src and text in mapping and not article[f"summary_{target}"]:
                article[f"summary_{target}"] = mapping[text]

    # Quota exhausted or a new story has no translation yet: keep the last
    # known good, fully translated story instead of showing an English card
    # in the Arabic/Russian layout.
    prev_by_url = {a.get("url"): a for a in prev_pool if a.get("url")}
    used_urls = {a["url"] for a in articles}
    spare = [a for a in prev_pool if a.get("url") not in used_urls]
    spare_at = 0
    for i, article in enumerate(articles):
        if complete(article):
            continue
        old = prev_by_url.get(article.get("url"))
        if old:
            for lang_code in ("en", "ru", "ar"):
                key = f"title_{lang_code}"
                if not article.get(key) and old.get(key):
                    article[key] = old[key]
            for key in ("summary_en", "summary_ru", "summary_ar"):
                if not article.get(key) and old.get(key) and old.get("summary") == article.get("summary"):
                    article[key] = old[key]
        if complete(article):
            continue
        while spare_at < len(spare) and not complete(spare[spare_at]):
            spare_at += 1
        if spare_at < len(spare):
            replacement = spare[spare_at]
            spare_at += 1
            text = raw_summaries.get(replacement.get("url", "")) or f"Report from {replacement.get('source', '')}."
            native = replacement.get("language", "en")
            replacement["summary"] = text
            replacement["summary_en"] = text if native == "en" else ""
            replacement["summary_ru"] = text if native == "ru" else ""
            replacement["summary_ar"] = text if native == "ar" else ""
            replacement["image_url"] = ""
            replacement["id"] = hashlib.md5(replacement["url"].encode("utf-8")).hexdigest()[:12]
            articles[i] = replacement

    # Download images locally so photos work every time, even offline.
    saved = 0
    for article in articles[:IMAGE_COUNT]:
        existing = article.get("image") or ""
        if existing and os.path.exists(os.path.join(BASE, existing)):
            saved += 1  # story reused from the previous dataset, image already local
        else:
            article["image"] = save_image(article["id"], article.get("image_url", ""))
            if article["image"]:
                saved += 1
        article.pop("image_url", None)
    for article in articles[IMAGE_COUNT:]:
        article.pop("image_url", None)
    for article in articles:
        if not article.get("image"):
            article["image"] = "data/images/placeholder_" + article["category"] + ".svg"

    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source": "Publisher RSS feeds",
        "count": len(articles),
        "articles": articles,
    }

    temp = DATA_FILE + ".tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(temp, DATA_FILE)

    js_temp = JS_FILE + ".tmp"
    with open(js_temp, "w", encoding="utf-8") as f:
        f.write("window.NEWS_DATA = ")
        json.dump(payload, f, ensure_ascii=False)
        f.write(";\n")
    os.replace(js_temp, JS_FILE)

    # Separate technology dataset: all tech stories from the feeds, not just
    # the top 60 world headlines. This powers tech.html.
    promo_titles = {"tech now", "tech life", "tech daily", "technology"}
    tech_items = [it for it in raw
                  if (it["default_category"] == "tech" or categorize(it) == "tech")
                  and len(it["title"]) >= 20 and it["title"].strip().lower() not in promo_titles]
    tech_best = {}
    for item in tech_items:
        key = story_key(item["title"])
        current = tech_best.get(key)
        if current is None or score_article(item, source_counts) > score_article(current, source_counts):
            tech_best[key] = item
    tech_ranked = sorted(tech_best.values(),
                         key=lambda it: (score_article(it, source_counts), it["date"]), reverse=True)[:TECH_COUNT]
    tech_articles = []

    # Headlines and descriptions change slightly between fetches. Keep the
    # previous translation for the same story URL so RU/AR never flip back
    # to English just because a feed edited a word or two.
    prev_tech_by_url = {}
    if os.path.exists(TECH_FILE):
        try:
            with open(TECH_FILE, encoding="utf-8") as f:
                for old in json.load(f).get("articles", []):
                    if old.get("url"):
                        prev_tech_by_url[old["url"]] = old
        except Exception:
            prev_tech_by_url = {}

    for index, item in enumerate(tech_ranked):
        native = item["lang"]
        summary = item.get("summary", "")
        article_id = hashlib.md5(item["url"].encode("utf-8")).hexdigest()[:12]
        art = {
            "title": item["title"],
            "title_en": item["title"] if native == "en" else "",
            "title_ru": item["title"] if native == "ru" else "",
            "title_ar": item["title"] if native == "ar" else "",
            "summary": summary,
            "summary_en": summary if native == "en" else "",
            "summary_ru": summary if native == "ru" else "",
            "summary_ar": summary if native == "ar" else "",
            "url": item["url"],
            "image": "",
            "domain": item["domain"] or item["source"],
            "source": item["source"],
            "country": item["country"],
            "language": native,
            "date": item["date"],
            "category": "tech",
            "score": score_article(item, source_counts),
            "sources": source_counts.get(story_key(item["title"]), 1),
            "id": article_id,
        }
        for target in ("en", "ru", "ar"):
            if target == native:
                continue
            got = cached_translation(item["title"], native, target, conn)
            if got:
                art[f"title_{target}"] = got
            if summary:
                got_summary = cached_translation(summary, native, target, conn)
                if got_summary:
                    art[f"summary_{target}"] = got_summary
        old = prev_tech_by_url.get(art["url"])
        if old:
            for key in ("title_ru", "title_ar", "summary_ru", "summary_ar"):
                if not art.get(key) and old.get(key):
                    art[key] = old[key]
        art["image"] = save_image(article_id, item["image_url"]) if index < TECH_IMAGES else ""
        if not art["image"]:
            art["image"] = "data/images/placeholder_tech.svg"
        tech_articles.append(art)

    tech_payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source": "Technology RSS feeds",
        "count": len(tech_articles),
        "articles": tech_articles,
    }
    for path, inline in ((TECH_FILE, False), (TECH_JS_FILE, True)):
        temp = path + ".tmp"
        with open(temp, "w", encoding="utf-8") as f:
            if inline:
                f.write("window.TECH_DATA = ")
            json.dump(tech_payload, f, ensure_ascii=False, indent=None if inline else 2)
            if inline:
                f.write(";\n")
        os.replace(temp, path)

    conn.close()
    log(f"Done: {len(articles)} stories, {saved} local images, {translated} translations ({errors} feed errors).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        log(f"FATAL: {exc}")
        sys.exit(1)
