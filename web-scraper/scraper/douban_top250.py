import logging
import re

from bs4 import BeautifulSoup

from .base import BaseScraper

logger = logging.getLogger(__name__)


class DoubanTop250Scraper(BaseScraper):
    """豆瓣电影 Top250 爬虫。

    用法:
        scraper = DoubanTop250Scraper()
        movies = scraper.scrape()           # 爬取全部 250 条
        movies = scraper.scrape(pages=3)    # 只爬前 3 页（75 条）
    """

    BASE_URL = "https://movie.douban.com/top250"

    def scrape(self, pages: int = 10) -> list[dict]:
        """爬取豆瓣 Top250。

        Args:
            pages: 爬取页数，每页 25 条，最多 10 页（250 条）
        """
        if pages > 10:
            pages = 10
        logger.info("开始爬取豆瓣电影 Top250，共 %d 页", pages)
        return self.scrape_paginated(
            base_url=self.BASE_URL,
            total_pages=pages,
            page_param="start",
            page_size=25,
        )

    def parse_page(self, soup: BeautifulSoup, page_num: int) -> list[dict]:
        movies = []
        items = soup.select(".grid_view .item")

        for item in items:
            try:
                movie = self._parse_item(item)
                movie["page"] = page_num
                movies.append(movie)
            except Exception:
                logger.warning("解析第 %d 页某条目失败，已跳过", page_num)

        return movies

    def _parse_item(self, item: BeautifulSoup) -> dict:
        """解析单个电影条目。"""
        # 标题
        title_elem = item.select_one(".title")
        title = title_elem.text.strip() if title_elem else ""

        # 原名（第二个 .title，通常是英文名）
        original_title = ""
        all_titles = item.select(".title")
        if len(all_titles) > 1:
            original_title = all_titles[1].text.strip().lstrip("/ ")

        # 链接
        link_elem = item.select_one("a")
        link = link_elem.get("href", "") if link_elem else ""

        # 评分
        rating_elem = item.select_one(".rating_num")
        rating = float(rating_elem.text.strip()) if rating_elem else 0.0

        # 评价人数
        rating_people_elem = item.select_one(".star span:last-child")
        rating_people = 0
        if rating_people_elem:
            match = re.search(r"(\d+)", rating_people_elem.text)
            if match:
                rating_people = int(match.group(1))

        # 一句话评语
        quote_elem = item.select_one(".quote .inq")
        quote = quote_elem.text.strip() if quote_elem else ""

        # 排名
        rank_elem = item.select_one("em")
        rank = int(rank_elem.text.strip()) if rank_elem else 0

        return {
            "排名": rank,
            "电影名": title,
            "原名": original_title,
            "评分": rating,
            "评价人数": rating_people,
            "一句话": quote,
            "链接": link,
        }
