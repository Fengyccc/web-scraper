import logging

from bs4 import BeautifulSoup

from .base import BaseScraper

logger = logging.getLogger(__name__)


class BookScraper(BaseScraper):
    """图书信息爬虫 — 以 books.toscrape.com 为目标。

    这是一个专门用来练习爬虫的网站，有 1000 本图书、50 页分页。
    学会这个，换任何目标网站都只需要改 parse_page()。

    用法:
        scraper = BookScraper()
        books = scraper.scrape()           # 爬取全部
        books = scraper.scrape(pages=3)    # 只爬前 3 页
    """

    BASE_URL = "http://books.toscrape.com/catalogue/page-{page}.html"

    FIELD_NAMES = ["书名", "价格", "评分", "库存状态", "链接", "页码"]

    def scrape(self, pages: int = 50) -> list[dict]:
        """爬取图书信息。

        Args:
            pages: 爬取页数，每页约 20 本，最多 50 页
        """
        if pages > 50:
            pages = 50
        logger.info("开始爬取图书信息，共 %d 页", pages)

        all_books = []
        for page in range(1, pages + 1):
            url = self.BASE_URL.format(page=page)
            soup = self.fetch(url)
            books = self.parse_page(soup, page)
            all_books.extend(books)
            logger.info("第 %d/%d 页完成，获取 %d 本", page, pages, len(books))

            if page < pages:
                self._random_delay()

        return all_books

    def parse_page(self, soup: BeautifulSoup, page_num: int) -> list[dict]:
        books = []
        for article in soup.select("article.product_pod"):
            try:
                book = self._parse_book(article, page_num)
                books.append(book)
            except Exception:
                logger.warning("解析第 %d 页某条目失败，已跳过", page_num)
        return books

    def _parse_book(self, article: BeautifulSoup, page_num: int) -> dict:
        # 书名
        title_elem = article.select_one("h3 a")
        title = title_elem.get("title", "") if title_elem else ""

        # 链接
        link = ""
        if title_elem:
            href = title_elem.get("href", "")
            link = f"http://books.toscrape.com/catalogue/{href}" if href else ""

        # 价格
        price_elem = article.select_one(".price_color")
        price = price_elem.text.strip() if price_elem else ""

        # 是否有货
        avail_elem = article.select_one(".availability")
        available = avail_elem.text.strip() if avail_elem else ""

        # 星级评分（class 是 "star-rating One" / "star-rating Two" ...）
        star_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
        rating = 0
        star_elem = article.select_one(".star-rating")
        if star_elem:
            for cls in star_elem.get("class", []):
                if cls in star_map:
                    rating = star_map[cls]
                    break

        return {
            "书名": title,
            "价格": price,
            "评分": rating,
            "库存状态": available,
            "链接": link,
            "页码": page_num,
        }
