# CodeAlpha Task 1: Web Scraping

Collects book data from [Books to Scrape](https://books.toscrape.com), a public practice site,
and turns it into custom datasets, charts and a Word report.

**Author:** [Zobia Riaz](https://github.com/Zobia-Riaz)

## Task requirements

| Requirement | Where |
|---|---|
| BeautifulSoup / Scrapy | `src/scraper.py`, `src/books_spider.py` |
| Collect datasets from public web pages | `python run_all.py` writes `data/raw/books.csv` |
| No-code tools (Octoparse / ParseHub) | `docs/NoCode_Guide.md` |
| HTML structure and navigation | `docs/HTML_Navigation_Guide.md` |
| Custom datasets for analysis | `src/analyze.py` writes `results/data/` |

## Run it

```bash
pip install -r requirements.txt
python run_all.py          # scrape, clean, analyse, write results/Results_Report.docx
python -m pytest -q        # offline tests
scrapy runspider src/books_spider.py -O data/raw/books_scrapy.csv
```

Run the commands from the project folder. Options: `python src/scraper.py --categories Travel Mystery --details`

### Run on GitHub without installing anything

Upload the project to a repository (keep the `.github` folder), open **Actions**, choose
**Scrape books** and press **Run workflow**. The data and report are committed to the repository.

## Output files

| File | Content |
|---|---|
| `books_clean.csv` | All books, duplicates and invalid rows removed |
| `best_value_books.csv` | In stock, 4+ stars, £20 or less |
| `category_summary.csv` | Count, average price and rating per category |
| `books_with_price_band.csv` | Each book with a price band |

## Responsible scraping

The scraper reads `robots.txt`, identifies itself, waits between requests and collects no
personal data.
