"""
HTML 解析工具函数 - 日期解析、文本清洗等通用工具
"""

import re
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

# 支持的日期格式列表
DATE_FORMATS = [
    "%Y-%m-%d",          # 2024-01-15
    "%Y/%m/%d",          # 2024/01/15
    "%Y年%m月%d日",      # 2024年01月15日
    "%Y.%m.%d",          # 2024.01.15
    "%Y%m%d",            # 20240115
    "%m-%d",             # 01-15 (当年)
    "%m/%d",             # 01/15 (当年)
    "%m月%d日",          # 01月15日 (当年)
]

# 从文本中提取日期的正则模式
DATE_PATTERNS = [
    r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})[日]?",   # 2024-01-15 / 2024/01/15 / 2024年01月15日
    r"(\d{4})\.(\d{1,2})\.(\d{1,2})",                  # 2024.01.15
    r"(\d{4})(\d{2})(\d{2})",                           # 20240115
    r"(\d{1,2})[-/月](\d{1,2})[日]?",                   # 01-15 / 01月15日 (无年份)
]


def parse_date(date_str: str) -> Optional[datetime]:
    """
    解析日期字符串为 datetime 对象

    支持多种格式：
    - 2024-01-15, 2024/01/15, 2024年01月15日, 2024.01.15, 20240115
    - 01-15, 01/15, 01月15日 (默认当年)

    Args:
        date_str: 日期字符串

    Returns:
        Optional[datetime]: 解析成功返回 datetime，失败返回 None
    """
    if not date_str:
        return None

    date_str = date_str.strip()

    # 先尝试直接按格式逐一匹配
    for fmt in DATE_FORMATS:
        try:
            dt = datetime.strptime(date_str, fmt)
            # 对于缺少年份的格式，补上当前年份
            if dt.year == 1900 and "%" not in [f for f in ["%Y"] if f in fmt]:
                dt = dt.replace(year=datetime.now().year)
            return dt
        except ValueError:
            continue

    # 再尝试正则提取
    for pattern in DATE_PATTERNS:
        match = re.search(pattern, date_str)
        if match:
            groups = match.groups()
            try:
                if len(groups) == 3:
                    year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                    # 如果提取到的年份不合理（如只有两位数），使用当前年份
                    if year < 100:
                        year = datetime.now().year
                    return datetime(year, month, day)
                elif len(groups) == 2:
                    month, day = int(groups[0]), int(groups[1])
                    return datetime(datetime.now().year, month, day)
            except (ValueError, TypeError):
                continue

    logger.warning(f"无法解析日期字符串: {date_str}")
    return None


def clean_text(text: str) -> str:
    """
    清洗文本：去除多余空白、HTML 实体解码、去除首尾空白

    Args:
        text: 原始文本

    Returns:
        str: 清洗后的文本
    """
    if not text:
        return ""

    # 替换常见 HTML 实体
    text = text.replace("&nbsp;", " ")
    text = text.replace("&amp;", "&")
    text = text.replace("&lt;", "<")
    text = text.replace("&gt;", ">")

    # 合并连续空白字符
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_text_safe(element, default: str = "") -> str:
    """
    安全地从 BeautifulSoup 元素中提取文本

    Args:
        element: BeautifulSoup 元素对象
        default: 提取失败时的默认值

    Returns:
        str: 提取的文本或默认值
    """
    if element is None:
        return default
    try:
        return clean_text(element.get_text())
    except Exception:
        return default
