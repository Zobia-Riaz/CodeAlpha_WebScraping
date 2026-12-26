"""The same crawl written with Scrapy.

Run:  scrapy runspider src/books_spider.py -O data/raw/books_scrapy.csv
"""
import scrapy

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BooksSpider(scrapy.Spider):
    name = "books"
    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_DELAY": 0.5,
        "AUTOTHROTTLE_ENABLED": True,
        "USER_AGENT": "CodeAlpha-WebScraping-Student/1.0",
        "FEED_EXPORT_ENCODING": "utf-8",
    }

    def __init__(self, base_url="https://books.toscrape.com/", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.base_url = base_url

    async def start(self):  # Scrapy 2.13+
        yield scrapy.Request(self.base_url)

    def start_requests(self):  # older Scrapy
        yield scrapy.Request(self.base_url)

    def parse(self, response):
        for link in response.css("div.side_categories ul li ul li a"):
            name = "".join(link.css("::text").getall()).strip()
            yield response.follow(link, self.parse_category, cb_kwargs={"category": name})

    def parse_category(self, response, category):
        for card in response.css("article.product_pod"):
            classes = card.css("p.star-rating::attr(class)").get().split()
            price = card.css("p.price_color::text").get()
            yield {
                "title": card.css("h3 a::attr(title)").get(),
                "category": category,
                "price_gbp": float("".join(c for c in price if c.isdigit() or c == ".")),
                "rating": next(RATINGS[c] for c in classes if c in RATINGS),
                "in_stock": "In stock" in " ".join(card.css("p.availability::text").getall()),
                "url": response.urljoin(card.css("h3 a::attr(href)").get()),
            }
        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, self.parse_category,
                                  cb_kwargs={"category": category})
