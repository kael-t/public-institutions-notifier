"""
通知基类 - 定义所有通知渠道必须遵循的统一接口
"""

from abc import ABC, abstractmethod
from typing import List

from src.models.announcement import Announcement


class BaseNotifier(ABC):
    """通知渠道抽象基类"""

    @abstractmethod
    def send(self, announcements: List[Announcement]) -> bool:
        """
        发送通知

        Args:
            announcements: 需要通知的公告列表

        Returns:
            bool: 发送成功返回 True，失败返回 False
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """
        返回通知渠道名称

        Returns:
            str: 渠道名称
        """
        pass

    def is_configured(self) -> bool:
        """
        检查当前渠道是否已配置（子类可覆写以实现更精确的检查）

        Returns:
            bool: 已配置返回 True，未配置返回 False（未配置时 send 应自动跳过）
        """
        return True
