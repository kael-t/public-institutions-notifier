"""
核心编排服务 - 串联 爬取 → 增量过滤 → 多渠道通知 → 标记已处理 的完整流程
各步骤独立异常隔离，单步失败不中断整体流程
"""

import logging
from dataclasses import dataclass, field
from typing import List

from src.crawlers.panyu_gov import PanyuGovCrawler
from src.storage.json_storage import JsonStorage
from src.notifiers.email_notifier import EmailNotifier
from src.notifiers.wechat_work_notifier import WechatWorkNotifier
from src.notifiers.dingtalk_notifier import DingtalkNotifier
from src.notifiers.push_notifier import PushNotifier
from src.models.announcement import Announcement
from config.settings import settings

logger = logging.getLogger(__name__)


@dataclass
class NotifierResult:
    """单个通知渠道的执行结果"""
    name: str
    success: bool
    error: str = ""


@dataclass
class ExecutionResult:
    """完整执行结果统计"""
    fetched_count: int = 0
    new_count: int = 0
    notifier_results: List[NotifierResult] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def summary(self) -> str:
        """生成执行摘要文本"""
        lines = [
            f"=== 执行结果 ===",
            f"爬取公告数: {self.fetched_count}",
            f"新增公告数: {self.new_count}",
            "",
            "通知渠道:",
        ]
        for nr in self.notifier_results:
            status = "✓ 成功" if nr.success else "✗ 失败"
            lines.append(f"  - {nr.name}: {status}")
            if nr.error:
                lines.append(f"    错误: {nr.error}")

        if self.errors:
            lines.append("")
            lines.append("错误信息:")
            for err in self.errors:
                lines.append(f"  - {err}")

        return "\n".join(lines)


class MonitorService:
    """核心编排服务 — 政府网站公告监控与通知"""

    def __init__(self):
        # 初始化爬虫
        self.crawler = PanyuGovCrawler(target_url=settings.TARGET_URL)

        # 初始化存储
        self.storage = JsonStorage(storage_path=settings.STORAGE_PATH)

        # 初始化所有通知渠道
        self.notifiers = [
            EmailNotifier(),
            WechatWorkNotifier(),
            DingtalkNotifier(),
            PushNotifier(),
        ]

    def run(self) -> ExecutionResult:
        """
        执行完整的监控流程：
        爬取 → 增量过滤 → 多渠道通知 → 标记已处理

        Returns:
            ExecutionResult: 结构化的执行结果统计
        """
        result = ExecutionResult()

        # 步骤 1：爬取公告列表
        all_announcements = self._fetch_announcements(result)
        result.fetched_count = len(all_announcements)
        if not all_announcements:
            logger.info("未获取到任何公告，流程结束")
            logger.info(result.summary())
            return result

        # 步骤 2：增量过滤（排除已处理的）
        new_announcements = self._filter_new(all_announcements, result)
        result.new_count = len(new_announcements)
        if not new_announcements:
            logger.info("无新公告，跳过通知")
            logger.info(result.summary())
            return result

        # 步骤 3：多渠道通知
        self._notify_all(new_announcements, result)

        # 步骤 4：标记已处理（即使部分通知失败也标记，避免重复通知）
        self._mark_processed(new_announcements, result)

        logger.info(result.summary())
        return result

    def _fetch_announcements(self, result: ExecutionResult) -> List[Announcement]:
        """步骤 1：爬取公告列表（独立 try-catch）"""
        try:
            logger.info("步骤 1/4：开始爬取公告...")
            announcements = self.crawler.fetch_announcements()
            logger.info(f"爬取完成，共 {len(announcements)} 条")
            return announcements
        except Exception as e:
            error_msg = f"爬取失败: {e}"
            logger.error(error_msg)
            result.errors.append(error_msg)
            return []

    def _filter_new(
        self, announcements: List[Announcement], result: ExecutionResult
    ) -> List[Announcement]:
        """步骤 2：增量过滤（独立 try-catch）"""
        try:
            logger.info("步骤 2/4：增量过滤中...")
            new_list = []
            for ann in announcements:
                if not self.storage.is_processed(ann.unique_id):
                    new_list.append(ann)
                else:
                    logger.debug(f"已处理过，跳过: {ann.title}")
            logger.info(f"过滤完成，{len(new_list)} 条新公告")
            return new_list
        except Exception as e:
            error_msg = f"过滤失败: {e}"
            logger.error(error_msg)
            result.errors.append(error_msg)
            return []

    def _notify_all(
        self, announcements: List[Announcement], result: ExecutionResult
    ):
        """步骤 3：多渠道通知（每个渠道独立 try-catch）"""
        logger.info("步骤 3/4：发送通知...")
        for notifier in self.notifiers:
            try:
                success = notifier.send(announcements)
                result.notifier_results.append(
                    NotifierResult(name=notifier.get_name(), success=success)
                )
            except Exception as e:
                error_msg = f"{notifier.get_name()} 通知异常: {e}"
                logger.error(error_msg)
                result.notifier_results.append(
                    NotifierResult(name=notifier.get_name(), success=False, error=str(e))
                )
                result.errors.append(error_msg)

    def _mark_processed(
        self, announcements: List[Announcement], result: ExecutionResult
    ):
        """步骤 4：标记已处理（独立 try-catch）"""
        try:
            logger.info("步骤 4/4：标记已处理...")
            for ann in announcements:
                self.storage.mark_as_processed(ann.unique_id)
            logger.info(f"已标记 {len(announcements)} 条为已处理")
        except Exception as e:
            error_msg = f"标记已处理失败: {e}"
            logger.error(error_msg)
            result.errors.append(error_msg)
