![Web Scraping Pipeline](docs/images/banner.png)

# CodeAlpha Task 1: Web Scraping

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-4-4B8BBE)
![Scrapy](https://img.shields.io/badge/Scrapy-2.x-60A839?logo=scrapy&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Cleaning-150458?logo=pandas&logoColor=white)

A Python pipeline that collects book data from [Books to Scrape](https://books.toscrape.com), a public
practice website, and turns it into clean datasets, charts and a Word report.

## How it works

![Pipeline](docs/images/pipeline.png)

**[See the scraped results and charts →](results/README.md)**

## Table of Contents

- [Features](#-features)
- [Task Requirements](#-task-requirements)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Data Dictionary](#-data-dictionary)
- [Outputs](#-outputs)
- [Testing](#-testing)
- [Responsible Scraping](#-responsible-scraping)
- [Author](#-author)

##  Features

- Two scrapers: **BeautifulSoup** and **Scrapy**
- Category and multi-page navigation
- Optional detail-page scraping for UPC and stock count
- Retries, request delays and `robots.txt` checks
- Data cleaning, custom datasets and charts
- Automatic Word report
- GitHub Actions workflow to run it online
- Five charts and a results page

##  Task Requirements

| Requirement | Where |
|---|---|
| BeautifulSoup / Scrapy | `src/scraper.py`, `src/books_spider.py` |
| Collect datasets from public web pages | `run_all.py` |
| No-code tools (Octoparse / ParseHub) | [No-Code Guide](docs/NoCode_Guide.md) |
| HTML structure and navigation | [HTML Navigation Guide](docs/HTML_Navigation_Guide.md) |
| Custom datasets for analysis | `src/analyze.py` |

## Project Structure

```text
CodeAlpha_WebScraping/
├── .github/workflows/scrape.yml   # Run the scraper on GitHub
├── docs/                          # Documentation and guides
├── src/
│   ├── scraper.py                 # BeautifulSoup scraper
│   ├── books_spider.py            # Scrapy spider
│   └── analyze.py                 # Cleaning, datasets, charts, report
├── results/                       # Created by the pipeline
├── tests/                         # Offline tests
├── requirements.txt
└── run_all.py                     # Full pipeline in one command
```

##  Getting Started

Run these from the project folder:

```bash
pip install -r requirements.txt
python run_all.py
```

Other options:

```bash
# Selected categories, with detail pages
python src/scraper.py --categories Travel Mystery --details

# Scrapy version
scrapy runspider src/books_spider.py -O data/raw/books_scrapy.csv
```

**No installation:** upload the project to GitHub (including the `.github` folder), open **Actions**,
select **Scrape books** and click **Run workflow**.

##  Data Dictionary

Columns in `data/raw/books.csv`:

| Column | Description |
|---|---|
| `title` | Full book title |
| `category` | Category from the site menu |
| `price_gbp` | Price in British pounds |
| `rating` | Star rating from 1 to 5 |
| `in_stock` | `True` if the book is available |
| `stock_count` | Copies available (filled with `--details`) |
| `upc` | Product code (filled with `--details`) |
| `url` | Link to the book page |
| `scraped_at` | Collection time in UTC |

##  Outputs

`run_all.py` creates these in `results/`:

| File | Content |
|---|---|
| `data/books_clean.csv` | Books with duplicates and invalid rows removed |
| `data/best_value_books.csv` | In stock, 4+ stars, £20 or less |
| `data/category_summary.csv` | Book count, average price and rating per category |
| `data/books_with_price_band.csv` | Each book with a price band |
| `charts/` | Price distribution, ratings, largest categories, price by category and rating |
| `README.md` | Findings and charts, shown on GitHub |
| `Results_Report.docx` | Summary of findings |

##  Testing

```bash
python -m pytest -q
```

The tests use a small local stand-in site with invented books, so they need no internet connection.
They cover price parsing, navigation, pagination, detail pages, the report and the Scrapy spider.

##  Responsible Scraping

The scrapers follow `robots.txt`, identify themselves, pause between requests and collect no personal
data. The site's prices and ratings are sample values, not real market data.

##  Author

**Zobia Riaz**, CodeAlpha Data Analytics Intern
GitHub: [@Zobia-Riaz](https://github.com/Zobia-Riaz)
