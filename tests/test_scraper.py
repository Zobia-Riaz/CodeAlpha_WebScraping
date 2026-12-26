import subprocess
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
import analyze  # noqa: E402
import scraper  # noqa: E402
from make_test_site import build  # noqa: E402


@pytest.fixture
def site(tmp_path):
    build(tmp_path / "site")
    handler = partial(SimpleHTTPRequestHandler, directory=str(tmp_path / "site"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()


def test_parse_price():
    assert scraper.parse_price("Â£51.77") == 51.77


def test_navigation_pagination_and_details(site):
    books = scraper.scrape(site, details=True, delay=0)
    assert [b["title"] for b in books] == [f"Test Book {n}" for n in range(1, 5)]
    assert books[0]["rating"] == 5 and books[0]["stock_count"] == 7
    assert books[3]["category"] == "Mystery"


def test_datasets_and_report(site, tmp_path):
    csv_path = tmp_path / "books.csv"
    scraper.save_csv(scraper.scrape(site, delay=0), csv_path)
    analyze.run(csv_path, tmp_path / "out", source="local test site")
    best = pd.read_csv(tmp_path / "out/data/best_value_books.csv")
    assert list(best.title) == ["Test Book 1", "Test Book 3"]
    assert (tmp_path / "out/Results_Report.docx").exists()
    assert (tmp_path / "out/README.md").exists()
    assert len(list((tmp_path / "out/charts").glob("*.png"))) == 5


def test_scrapy_spider(site, tmp_path):
    out = tmp_path / "spider.csv"
    subprocess.run([sys.executable, "-m", "scrapy", "runspider", str(ROOT / "src/books_spider.py"),
                    "-a", f"base_url={site}", "-O", str(out)], check=True, capture_output=True,
                   timeout=60)
    assert len(pd.read_csv(out)) == 4
