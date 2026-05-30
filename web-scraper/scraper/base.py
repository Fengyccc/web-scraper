import time
import random
import logging
from abc import ABC, abstractmethod
from typing import Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """爬虫基类 — 封装了请求头、重试、延时这些通用逻辑。

    你只需要继承它，然后实现 parse_page() 方法即可。
    """

    # 多个 User-Agent 轮换，降低被识别为爬虫的概率
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 Edg/130.0.0.0",
    ]

    def __init__(
        self,
        min_delay: float = 1.0,
        max_delay: float = 3.0,
        max_retries: int = 3,
        timeout: int = 15,
    ):
        """
        Args:
            min_delay: 两次请求之间的最小等待秒数
            max_delay: 两次请求之间的最大等待秒数（实际等待时间随机取值）
            max_retries: 请求失败时的最大重试次数
            timeout: 单次请求的超时秒数
        """
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.max_retries = max_retries
        self.timeout = timeout
        self.session = requests.Session()

    def _random_delay(self):
        """随机等待一段时间，模拟人类浏览行为。"""
        delay = random.uniform(self.min_delay, self.max_delay)
        logger.debug("等待 %.1f 秒...", delay)
        time.sleep(delay)

    def _random_headers(self) -> dict:
        """每次请求随机选一个 User-Agent。"""
        return {
            "User-Agent": random.choice(self.USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }

    def fetch(self, url: str, params: Optional[dict] = None) -> BeautifulSoup:
        """请求一个 URL，返回 BeautifulSoup 对象。

        内置重试 + 指数退避：失败后等待 2s、4s、8s 再重试。
        """
        for attempt in range(self.max_retries):
            try:
                logger.info("请求: %s", url)
                resp = self.session.get(
                    url,
                    headers=self._random_headers(),
                    params=params,
                    timeout=self.timeout,
                )
                resp.raise_for_status()
                resp.encoding = resp.apparent_encoding or "utf-8"
                return BeautifulSoup(resp.text, "lxml")

            except requests.RequestException as e:
                wait = 2 ** (attempt + 1)
                if attempt < self.max_retries - 1:
                    logger.warning("请求失败 (第%d次): %s，%d秒后重试", attempt + 1, e, wait)
                    time.sleep(wait)
                else:
                    logger.error("请求失败，已达最大重试次数: %s", e)
                    raise

        raise RuntimeError("不可达")

    def scrape_paginated(
        self,
        base_url: str,
        total_pages: int,
        page_param: str = "start",
        page_size: int = 25,
    ) -> list[dict]:
        """通用分页爬取方法。

        Args:
            base_url: 基础 URL
            total_pages: 总页数
            page_param: URL 中表示页码的参数名
            page_size: 每页条数

        Returns:
            所有页面爬取结果的汇总列表
        """
        all_items = []
        for page in range(total_pages):
            offset = page * page_size
            url = f"{base_url}?{page_param}={offset}"
            soup = self.fetch(url)
            items = self.parse_page(soup, page + 1)
            all_items.extend(items)
            logger.info("第 %d/%d 页完成，获取 %d 条", page + 1, total_pages, len(items))

            if page < total_pages - 1:
                self._random_delay()

        return all_items

    @abstractmethod
    def parse_page(self, soup: BeautifulSoup, page_num: int) -> list[dict]:
        """解析单页数据 — 子类必须实现这个方法。

        Args:
            soup: 页面的 BeautifulSoup 对象
            page_num: 当前页码（从 1 开始）

        Returns:
            解析出的数据列表，每条数据是一个字典
        """
        ...
