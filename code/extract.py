"""

Step 1 -> Extract
Download regular season and playoff standings pages from Basketball Reference and save HTML in cache/raw so as to not download the same pages more than once.
"""
import os
import requests
import time

BASE_URL = "https://www.basketball-reference.com"
CACHE_DIR = "cache/raw"
HEADERS = {"User-Agent": "Mozilla/5.0 (IST356 project)"}  # Set a user agent to avoid being blocked by the website

FIRST_SEASON = 2025   # test -> change to 1984 for after it works
LAST_SEASON = 2026


def fetch_html(url, cache_path):
    """Fetch HTML from a URL and save it to a cache file."""
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return f.read()

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()  # raises error for bad responses


    with open(cache_path, "w", encoding="utf-8") as f:
        f.write(response.text)

    time.sleep(4)  # sleep for 4 seconds to avoid overwhelming the server
    return response.text

def extract_all():
    """Download and cache all regular season and playoff standings pages, skipping any that have already been downloaded and cached."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    for season in range(FIRST_SEASON, LAST_SEASON + 1):
        pages = {
            "regular_season": f"{BASE_URL}/leagues/NBA_{season}_standings.html",
            "playoffs": f"{BASE_URL}/playoffs/NBA_{season}_standings.html"
        }
        for kind, url in pages.items():
            try:
                fetch_html(url, f"{CACHE_DIR}/{season}_{kind}.html")
                print("ok", season, kind)
            except Exception as e:
                print("error", season, kind, e)

                
if __name__ == "__main__":
    extract_all()