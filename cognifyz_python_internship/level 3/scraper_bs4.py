#!/usr/bin/env python3
"""
scraper_bs4.py
Simple, polite web scraper using requests + BeautifulSoup.
Usage:
    python scraper_bs4.py "https://example.com" "css-selector" output.csv
Example:
    python scraper_bs4.py "https://news.ycombinator.com" ".athing .title a" hn_titles.csv
"""

import sys
import time
import csv
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import urllib.robotparser

# --- Config ---
USER_AGENT = "Mozilla/5.0 (compatible; MyScraper/1.0; +https://example.com/bot)"
REQUEST_DELAY = 1.0  # seconds between requests (politeness)

# --- Helpers ---
def can_fetch(url, user_agent=USER_AGENT):
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.set_url(robots_url)
        rp.read()
        return rp.can_fetch(user_agent, url)
    except Exception:
        # If robots.txt can't be read, be conservative and allow (or you may choose False)
        return True

def fetch_html(url):
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    return resp.text

def extract_by_selector(html, base_url, selector, attr=None):
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for el in soup.select(selector):
        text = el.get_text(strip=True)
        if attr:
            value = el.get(attr)
            if value:
                value = urljoin(base_url, value)
        else:
            value = None
        items.append({"text": text, "attr": value})
    return items

# --- Main ---
def main():
    if len(sys.argv) < 4:
        print("Usage: python scraper_bs4.py <url> <css-selector> <output.csv> [attr]")
        print("Example: python scraper_bs4.py https://news.ycombinator.com '.athing .title a' hn_titles.csv href")
        sys.exit(1)

    url = sys.argv[1]
    selector = sys.argv[2]
    out_file = sys.argv[3]
    attr = sys.argv[4] if len(sys.argv) > 4 else None

    if not can_fetch(url):
        print(f"Robots.txt disallows scraping {url} with user-agent {USER_AGENT}. Aborting.")
        sys.exit(1)

    print(f"Fetching: {url}")
    try:
        html = fetch_html(url)
    except requests.RequestException as e:
        print("Error fetching page:", e)
        sys.exit(1)

    items = extract_by_selector(html, url, selector, attr)

    # Save to CSV
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if attr:
            writer.writerow(["text", attr])
            for it in items:
                writer.writerow([it["text"], it["attr"] or ""])
        else:
            writer.writerow(["text"])
            for it in items:
                writer.writerow([it["text"]])

    print(f"Saved {len(items)} items to {out_file}")

    # Politeness: if you would continue to crawl other pages, sleep between requests
    time.sleep(REQUEST_DELAY)

if __name__ == "__main__":
    main()
