"""
爬虫抽象基类 - 定义所有爬虫实现必须遵循的统一接口
"""

from abc import ABC, abstractmethod
from typing import List

from src.models.announcement import Announcement


class BaseCrawler(ABC):
    """爬虫抽象基类"""

    @abstractmethod
    def fetch_announcements(self) -> List[Announcement]:
        """
        获取最新公告列表

        Returns:
            List[Announcement]: 公告对象列表
        """
        pass

    @abstractmethod
    def get_source_name(self) -> str:
        """
        返回来源名称

        Returns:
            str: 来源名称字符串
        """
        pass
