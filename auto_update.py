#!/usr/bin/env python3
"""Runs the news fetcher forever, every NEWS_FETCH_MINUTES (default 10)."""
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_news import main, log, FETCH_MINUTES  # noqa: E402


def run():
    log(f"Auto-updater started. Interval: {FETCH_MINUTES} minutes.")
    while True:
        try:
            main()
        except Exception as exc:
            log(f"Auto-update cycle failed: {exc}")
        log(f"Sleeping until {datetime.now().strftime('%H:%M')} + {FETCH_MINUTES} min...")
        time.sleep(max(FETCH_MINUTES, 1) * 60)


if __name__ == '__main__':
    try:
        run()
    except KeyboardInterrupt:
        log("Auto-updater stopped by user.")
