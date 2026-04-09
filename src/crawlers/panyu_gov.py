"""
番禺区政府招考信息爬虫实现
- 使用 BeautifulSoup 解析 HTML
- 多选择器容错适配页面结构变化
- 自动处理相对路径转绝对路径
- 从文本中正则提取日期
"""

import logging
from typing import List, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from src.crawlers.base import BaseCrawler
from src.crawlers.utils.http_client import HttpClient
from src.crawlers.utils.parser import parse_date, extract_text_safe
from src.models.announcement import Announcement, AnnouncementSource

logger = logging.getLogger(__name__)


class PanyuGovCrawler(BaseCrawler):
    """番禺区政府招考信息爬虫"""

    # 目标 URL
    DEFAULT_URL = "http://www.panyu.gov.cn/zwgk/rsgk/zkxx/"

    # 公告列表容器 — 多组 CSS 选择器容错
    LIST_SELECTORS = [
        "ul.list li",
        "ul.news_list li",
        ".list-ul li",
        ".news-list li",
        "div.list div.item",
        ".content-list .item",
        "table tr",
        "li",
    ]

    # 标题选择器（在列表项内部）
    TITLE_SELECTORS = [
        "a",
        "a.title",
        ".title a",
        "span.title",
    ]

    # 日期选择器
    DATE_SELECTORS = [
        "span.date",
        "span.time",
        ".date",
        ".time",
        "i",
    ]

    def __init__(self, target_url: str = None, http_client: HttpClient = None):
        self.target_url = target_url or self.DEFAULT_URL
        self.http_client = http_client or HttpClient()

    def get_source_name(self) -> str:
        return "番禺区政府"

    def fetch_announcements(self) -> List[Announcement]:
        """爬取番禺区政府招考信息页面的公告列表"""
        logger.info(f"开始爬取: {self.target_url}")

        try:
            response = self.http_client.get(self.target_url)
            response.encoding = response.apparent_encoding or "utf-8"
        except Exception as e:
            logger.error(f"获取页面失败: {e}")
            return []

        html_content = response.text

        # 检测是否疑似 JS 动态渲染页面
        if self._is_js_rendered(html_content):
            logger.warning(
                "目标页面可能需要 JS 渲染，静态解析可能无法获取完整内容"
            )

        return self._parse_announcements(html_content)

    def _is_js_rendered(self, html: str) -> bool:
        """简单检测页面是否依赖 JS 渲染"""
        js_indicators = ["require(", "angular", "vue-app", "__NEXT_DATA__"]
        return any(indicator in html.lower() for indicator in js_indicators)

    def _parse_announcements(self, html: str) -> List[Announcement]:
        """解析 HTML 内容，提取公告列表"""
        soup = BeautifulSoup(html, "lxml")
        announcements = []

        # 尝试多组列表选择器
        list_items = None
        for selector in self.LIST_SELECTORS:
            list_items = soup.select(selector)
            if list_items and len(list_items) > 1:
                logger.debug(f"使用选择器 '{selector}' 匹配到 {len(list_items)} 条")
                break

        if not list_items:
            logger.error("所有列表选择器均未匹配到元素，请检查页面结构")
            return []

        for item in list_items:
            try:
                announcement = self._parse_item(item)
                if announcement:
                    announcements.append(announcement)
            except Exception as e:
                logger.debug(f"解析单条公告失败，跳过: {e}")
                continue

        logger.info(f"共解析到 {len(announcements)} 条公告")
        return announcements

    def _parse_item(self, item) -> Optional[Announcement]:
        """解析单个列表项为 Announcement 对象"""
        # 提取标题和链接
        title, url = self._extract_title_and_url(item)
        if not title or not url:
            return None

        # 提取发布日期
        publish_date = self._extract_date(item)

        return Announcement(
            title=title,
            url=url,
            publish_date=publish_date,
            source=AnnouncementSource.PANYU_GOV,
        )

    def _extract_title_and_url(self, item) -> tuple:
        """从列表项中提取标题和链接"""
        for selector in self.TITLE_SELECTORS:
            link = item.select_one(selector)
            if link and link.get("href"):
                title = extract_text_safe(link)
                href = link.get("href", "")
                # 相对路径转绝对 URL
                url = urljoin(self.target_url, href) if href else ""
                if title and url:
                    return title, url
        return None, None

    def _extract_date(self, item) -> Optional[any]:
        """从列表项中提取发布日期"""
        # 先尝试专用日期元素
        for selector in self.DATE_SELECTORS:
            date_elem = item.select_one(selector)
            if date_elem:
                date_text = extract_text_safe(date_elem)
                parsed = parse_date(date_text)
                if parsed:
                    return parsed

        # 回退：从整个列表项文本中用正则提取日期
        item_text = extract_text_safe(item)
        if item_text:
            parsed = parse_date(item_text)
            if parsed:
                return parsed

        # 无法提取日期时使用当前时间
        from datetime import datetime
        logger.debug(f"无法提取日期，使用当前时间。原文: {item_text[:50]}")
        return datetime.now()
