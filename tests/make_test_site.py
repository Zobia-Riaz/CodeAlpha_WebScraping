"""Builds a tiny stand-in bookstore with the same HTML structure, for offline testing.
All titles and prices are invented test data."""
import sys
from pathlib import Path

MENU = ('<div class="side_categories"><ul><li><a href="#">Books</a><ul>'
        '<li><a href="/travel/index.html"> Travel </a></li>'
        '<li><a href="/mystery/index.html"> Mystery </a></li></ul></li></ul></div>')


def card(n, price, stars):
    return (f'<article class="product_pod"><p class="star-rating {stars}"></p>'
            f'<h3><a href="book{n}.html" title="Test Book {n}">Test...</a></h3>'
            f'<p class="price_color">£{price}</p>'
            '<p class="instock availability"> In stock </p></article>')


def page(body):
    return f'<!doctype html><html><head><meta charset="utf-8"></head><body>{body}</body></html>'


def detail(n):
    return page(f'<table><tr><th>UPC</th><td>TEST{n}</td></tr>'
                '<tr><th>Availability</th><td>In stock (7 available)</td></tr></table>')


def build(root):
    root = Path(root)
    pages = {
        "index.html": page(MENU),
        "travel/index.html": page(card(1, "12.50", "Five") + card(2, "45.00", "Two")
                                  + '<li class="next"><a href="page-2.html">next</a></li>'),
        "travel/page-2.html": page(card(3, "19.99", "Four")),
        "mystery/index.html": page(card(4, "55.10", "One")),
        "travel/book1.html": detail(1), "travel/book2.html": detail(2),
        "travel/book3.html": detail(3), "mystery/book4.html": detail(4),
    }
    for name, html in pages.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1])
