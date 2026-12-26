"""BeautifulSoup scraper for https://books.toscrape.com (a public scraping sandbox).

Handles: category navigation, "next" pagination, detail pages, retries,
robots.txt and a polite delay between requests.
"""
import argparse
import csv
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://books.toscrape.com/"
USER_AGENT = "CodeAlpha-WebScraping-Student/1.0"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
FIELDS = ["title", "category", "price_gbp", "rating", "in_stock", "stock_count",
          "upc", "url", "scraped_at"]
log = logging.getLogger("scraper")


def parse_price(text):
    """'£51.77' (or mis-decoded 'Â£51.77') -> 51.77"""
    return float("".join(c for c in text if c.isdigit() or c == "."))


def parse_categories(html, page_url):
    soup = BeautifulSoup(html, "lxml")
    links = soup.select("div.side_categories ul li ul li a")
    return [(a.get_text(strip=True), urljoin(page_url, a["href"])) for a in links]


def parse_listing(html, page_url, category):
    """Return (books on this page, next page URL or None)."""
    soup = BeautifulSoup(html, "lxml")
    books = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        classes = card.select_one("p.star-rating")["class"]
        books.append({
            "title": link["title"],  # the visible text is truncated
            "category": category,
            "price_gbp": parse_price(card.select_one("p.price_color").get_text()),
            "rating": next(RATINGS[c] for c in classes if c in RATINGS),
            "in_stock": "In stock" in card.select_one("p.availability").get_text(),
            "stock_count": "",
            "upc": "",
            "url": urljoin(page_url, link["href"]),
        })
    nxt = soup.select_one("li.next a")
    return books, urljoin(page_url, nxt["href"]) if nxt else None


def parse_detail(html):
    soup = BeautifulSoup(html, "lxml")
    table = {r.th.get_text(strip=True): r.td.get_text(strip=True)
             for r in soup.select("table tr")}
    digits = "".join(c for c in table.get("Availability", "") if c.isdigit())
    return {"upc": table.get("UPC", ""), "stock_count": int(digits) if digits else ""}


class PoliteClient:
    def __init__(self, base_url, delay=0.5):
        self.delay = delay
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
        for scheme in ("http://", "https://"):
            self.session.mount(scheme, HTTPAdapter(max_retries=retry))
        self.robots = RobotFileParser()
        response = self.session.get(urljoin(base_url, "/robots.txt"), timeout=20)
        if response.status_code >= 500:
            response.raise_for_status()
        self.robots.parse(response.text.splitlines() if response.ok else [])

    def get(self, url):
        if not self.robots.can_fetch(USER_AGENT, url):
            raise PermissionError(f"robots.txt disallows {url}")
        time.sleep(self.delay)
        response = self.session.get(url, timeout=20)
        response.raise_for_status()
        response.encoding = "utf-8"
        return response.text


def scrape(base_url=BASE_URL, details=False, delay=0.5, categories=None):
    client = PoliteClient(base_url, delay)
    wanted = {c.lower() for c in categories or []}
    found = parse_categories(client.get(base_url), base_url)
    books = []
    for name, url in found:
        if wanted and name.lower() not in wanted:
            continue
        while url:
            page, url = parse_listing(client.get(url), url, name)
            books.extend(page)
        log.info("%s done (%d books so far)", name, len(books))
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for book in books:
        if details:
            book.update(parse_detail(client.get(book["url"])))
        book["scraped_at"] = stamp
    return books


def save_csv(rows, path):
    if not rows:
        raise SystemExit("No books were scraped. Check the site or the CSS selectors.")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base-url", default=BASE_URL)
    ap.add_argument("--out", default="data/raw/books.csv")
    ap.add_argument("--details", action="store_true", help="also visit every book page")
    ap.add_argument("--delay", type=float, default=0.5)
    ap.add_argument("--categories", nargs="*", help="e.g. Travel Mystery")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    try:
        rows = scrape(args.base_url, args.details, args.delay, args.categories)
    except (requests.RequestException, PermissionError) as error:
        sys.exit(f"Scraping stopped: {error}")
    save_csv(rows, args.out)
    log.info("Saved %d books to %s", len(rows), args.out)


if __name__ == "__main__":
    main()
