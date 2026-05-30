"""
网页数据抓取工具 — 命令行入口

用法示例:
    # 爬取图书信息（练习站，推荐入门）
    python main.py book
    python main.py book --pages 5 --format excel

    # 爬取豆瓣电影 Top250（需要绕过反爬，进阶玩法）
    python main.py douban
"""

import argparse
import logging
import sys

from scraper.book_scraper import BookScraper
from scraper.douban_top250 import DoubanTop250Scraper
from scraper.exporter import export_csv, export_excel

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)


def _safe_str(s):
    """将字符串转为终端可安全显示的 ASCII + 中文（过滤生僻字符）。"""
    return str(s).encode("gbk", errors="replace").decode("gbk", errors="replace")


def cmd_book(args):
    scraper = BookScraper(
        min_delay=args.min_delay,
        max_delay=args.max_delay,
    )
    books = scraper.scrape(pages=args.pages)

    print(f"\n共获取 {len(books)} 条数据\n")

    fields = ["书名", "价格", "评分", "库存状态", "链接", "页码"]
    print("=" * 80)
    print(f"{'书名':<50}{'价格':<12}{'评分':<8}库存状态")
    print("-" * 80)
    for b in books[:10]:
        print(
            f"{_safe_str(b['书名']):<50}{_safe_str(b['价格']):<12}{b['评分']:<8}{b['库存状态']}"
        )
    if len(books) > 10:
        print(f"... 还有 {len(books) - 10} 条")
    print("=" * 80)

    filename = args.output or "books"
    if args.format == "csv":
        export_csv(books, f"output/{filename}.csv", fields=fields)
    elif args.format == "excel":
        export_excel(books, f"output/{filename}.xlsx", fields=fields)
    else:
        export_csv(books, f"output/{filename}.csv", fields=fields)
        export_excel(books, f"output/{filename}.xlsx", fields=fields)


def cmd_douban(args):
    print(
        "\n豆瓣有较强的反爬机制（403 封锁、验证码、IP 风控）。\n"
        "如需爬取，需要添加 Cookie 和 Referer 头，请参考: "
        "https://www.douban.com/robots.txt\n"
    )
    scraper = DoubanTop250Scraper(
        min_delay=args.min_delay,
        max_delay=args.max_delay,
    )
    movies = scraper.scrape(pages=args.pages)

    print(f"\n共获取 {len(movies)} 条数据\n")

    fields = ["排名", "电影名", "评分", "评价人数", "一句话"]
    print("=" * 80)
    print(f"{'排名':<6}{'电影名':<30}{'评分':<8}{'评价人数':<12}一句话")
    print("-" * 80)
    for m in movies[:5]:
        print(
            f"{m['排名']:<6}{m['电影名']:<30}{m['评分']:<8}"
            f"{m['评价人数']:<12}{m['一句话']}"
        )
    if len(movies) > 5:
        print(f"... 还有 {len(movies) - 5} 条")
    print("=" * 80)

    filename = args.output or "douban_top250"
    if args.format == "csv":
        export_csv(movies, f"output/{filename}.csv", fields=fields)
    elif args.format == "excel":
        export_excel(movies, f"output/{filename}.xlsx", fields=fields)
    else:
        export_csv(movies, f"output/{filename}.csv", fields=fields)
        export_excel(movies, f"output/{filename}.xlsx", fields=fields)


def main():
    parser = argparse.ArgumentParser(
        description="网页数据抓取工具 — 把网页上的结构化信息变成 Excel 表格",
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # ---- book 子命令 ----
    book_parser = subparsers.add_parser("book", help="爬取图书信息（练习站，推荐）")
    book_parser.add_argument(
        "--pages", type=int, default=50, help="爬取页数（每页约 20 本，默认 50 页全部）"
    )
    book_parser.add_argument(
        "--format",
        choices=["csv", "excel", "both"],
        default="both",
        help="导出格式（默认 both）",
    )
    book_parser.add_argument(
        "--output", type=str, default=None, help="输出文件名（不含扩展名）"
    )
    book_parser.add_argument(
        "--min-delay", type=float, default=0.5, help="最小请求间隔秒数（默认 0.5）"
    )
    book_parser.add_argument(
        "--max-delay", type=float, default=1.5, help="最大请求间隔秒数（默认 1.5）"
    )
    book_parser.set_defaults(func=cmd_book)

    # ---- douban 子命令 ----
    douban_parser = subparsers.add_parser("douban", help="爬取豆瓣电影 Top250（需要绕过反爬）")
    douban_parser.add_argument(
        "--pages", type=int, default=10, help="爬取页数（每页 25 条，默认 10 页）"
    )
    douban_parser.add_argument(
        "--format",
        choices=["csv", "excel", "both"],
        default="both",
        help="导出格式（默认 both）",
    )
    douban_parser.add_argument(
        "--output", type=str, default=None, help="输出文件名（不含扩展名）"
    )
    douban_parser.add_argument(
        "--min-delay", type=float, default=1.5, help="最小请求间隔秒数（默认 1.5）"
    )
    douban_parser.add_argument(
        "--max-delay", type=float, default=3.5, help="最大请求间隔秒数（默认 3.5）"
    )
    douban_parser.set_defaults(func=cmd_douban)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
