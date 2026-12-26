"""One command: scrape the site, then build datasets, charts and the report."""
import sys

sys.path.insert(0, "src")
import analyze  # noqa: E402
import scraper  # noqa: E402

scraper.main(["--out", "data/raw/books.csv"])
analyze.run("data/raw/books.csv", "results")
