"""Clean the raw data, build custom datasets, draw charts and write the Word report."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt


def clean(df):
    df = df.copy()
    df["title"] = df["title"].str.strip()
    df = df.dropna(subset=["title", "price_gbp", "rating"])
    df = df.drop_duplicates(subset="url")
    return df[(df.price_gbp > 0) & df.rating.between(1, 5)].reset_index(drop=True)


def custom_datasets(df):
    cheap = df[(df.rating >= 4) & (df.price_gbp <= 20) & df.in_stock]
    summary = (df.groupby("category")
                 .agg(books=("title", "size"), avg_price_gbp=("price_gbp", "mean"),
                      avg_rating=("rating", "mean"))
                 .round(2).sort_values("books", ascending=False).reset_index())
    bands = df.assign(price_band=pd.cut(df.price_gbp, [0, 20, 35, 50, float("inf")],
                      labels=["0-20", "20.01-35", "35.01-50", "over 50"]))
    return {"best_value_books": cheap.sort_values(["rating", "price_gbp"], ascending=[False, True]),
            "category_summary": summary,
            "books_with_price_band": bands}


def charts(df, summary, folder):
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "axes.titlelocation": "left"})
    folder.mkdir(parents=True, exist_ok=True)
    paths = []

    def save(name):
        plt.tight_layout()
        plt.savefig(folder / name, dpi=150)
        plt.close()
        paths.append(folder / name)

    df.price_gbp.plot.hist(bins=20, title="Price distribution", figsize=(7, 4))
    plt.xlabel("Price (GBP)")
    save("price_distribution.png")
    df.rating.value_counts().sort_index().plot.bar(title="Books per star rating", figsize=(7, 4), rot=0)
    plt.xlabel("Stars")
    save("rating_counts.png")
    summary.head(10).iloc[::-1].plot.barh(x="category", y="books", legend=False,
                                          title="Largest categories", figsize=(7, 4))
    plt.ylabel("")
    save("top_categories.png")
    big = summary[summary.books >= summary.books.quantile(.75)].nlargest(10, "avg_price_gbp").iloc[::-1]
    big.plot.barh(x="category", y="avg_price_gbp", legend=False, color="#f47230",
                  title="Highest average price (larger categories)", figsize=(7, 4))
    plt.xlabel("GBP")
    plt.ylabel("")
    save("price_by_category.png")
    fig, ax = plt.subplots(figsize=(7, 4))
    stars = sorted(df.rating.unique())
    ax.boxplot([df.price_gbp[df.rating == s] for s in stars])
    ax.set_xticklabels(stars)
    ax.set(title="Price by star rating", xlabel="Stars", ylabel="GBP")
    save("price_by_rating.png")
    return paths


def gallery(df, datasets, chart_paths, folder, source):
    """Write results/README.md so GitHub shows the findings and charts."""
    lines = ["# Scraped results", "", f"Source: {source} (a practice site; values are not real market data).",
             f"Collected: {df.scraped_at.iloc[0]}" if "scraped_at" in df else "", "",
             "| Measure | Value |", "|---|---|",
             f"| Books | {len(df)} |", f"| Categories | {df.category.nunique()} |",
             f"| Average price | £{df.price_gbp.mean():.2f} |",
             f"| Median price | £{df.price_gbp.median():.2f} |",
             f"| Average rating | {df.rating.mean():.2f} / 5 |",
             f"| Rated 4+ and £20 or less, in stock | {len(datasets['best_value_books'])} |", ""]
    lines += [f"![{p.stem.replace('_', ' ')}](charts/{p.name})\n" for p in chart_paths]
    (folder / "README.md").write_text("\n".join(lines), encoding="utf-8")


def report(df, datasets, chart_paths, path, source):
    doc = Document()
    doc.styles["Normal"].font.size = Pt(11)
    doc.add_heading("Task 1: Web Scraping Report", 0)
    doc.add_paragraph("Zobia Riaz | CodeAlpha Data Analytics Internship")
    doc.add_heading("Objective", 1)
    doc.add_paragraph("Collect data from public web pages and turn it into custom datasets for analysis.")
    doc.add_heading("Data source and method", 1)
    doc.add_paragraph(f"Source: {source}. This is a sandbox site made for scraping practice; "
                      "its prices and ratings are not real market data.")
    for step in ("Read robots.txt and wait between requests.",
                 "Read the category menu, then follow each category's Next link.",
                 "Extract title, price, star rating, stock status and URL with CSS selectors.",
                 "Remove duplicates and invalid rows, then build the custom datasets."):
        doc.add_paragraph(step, style="List Number")
    doc.add_heading("Results", 1)
    doc.add_paragraph(f"Books: {len(df)}. Categories: {df.category.nunique()}. "
                      f"Average price: £{df.price_gbp.mean():.2f}. Median price: £{df.price_gbp.median():.2f}. "
                      f"Average rating: {df.rating.mean():.2f} of 5. "
                      f"Books rated 4+ and priced £20 or less: {len(datasets['best_value_books'])}.")
    table = doc.add_table(rows=1, cols=4, style="Light Grid Accent 1")
    for cell, text in zip(table.rows[0].cells, ["Category", "Books", "Avg price (£)", "Avg rating"]):
        cell.text = text
    for row in datasets["category_summary"].head(10).itertuples():
        for cell, value in zip(table.add_row().cells,
                               [row.category, row.books, f"{row.avg_price_gbp:.2f}", row.avg_rating]):
            cell.text = str(value)
    for chart in chart_paths:
        doc.add_picture(str(chart), width=Inches(6))
    doc.add_heading("Limitations", 1)
    doc.add_paragraph("One site and one point in time. The CSS selectors must be updated if the page layout changes. "
                      "Before scraping any real site, check its terms and robots.txt and avoid personal data.")
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)


def run(input_csv, outdir, source="https://books.toscrape.com"):
    out = Path(outdir)
    df = clean(pd.read_csv(input_csv))
    if df.empty:
        raise SystemExit("No valid rows to analyse.")
    datasets = custom_datasets(df)
    (out / "data").mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "data" / "books_clean.csv", index=False)
    for name, frame in datasets.items():
        frame.to_csv(out / "data" / f"{name}.csv", index=False)
    paths = charts(df, datasets["category_summary"], out / "charts")
    report(df, datasets, paths, out / "Results_Report.docx", source)
    gallery(df, datasets, paths, out, source)
    print(f"Done: {len(df)} books. See the '{out}' folder.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="data/raw/books.csv")
    ap.add_argument("--outdir", default="results")
    args = ap.parse_args()
    run(args.input, args.outdir)
