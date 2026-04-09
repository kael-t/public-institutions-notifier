"""
企业微信通知 - 通过 Webhook 发送 Markdown 格式消息
"""

import json
import logging
from typing import List

import requests

from src.notifiers.base import BaseNotifier
from src.models.announcement import Announcement
from config.settings import settings

logger = logging.getLogger(__name__)


class WechatWorkNotifier(BaseNotifier):
    """企业微信机器人 Webhook 通知"""

    def get_name(self) -> str:
        return "企业微信"

    def is_configured(self) -> bool:
        return bool(settings.WECHAT_WEBHOOK_URL)

    def send(self, announcements: List[Announcement]) -> bool:
        if not self.is_configured():
            logger.info("企业微信通知未配置，跳过")
            return True

        if not announcements:
            logger.info("无新公告，跳过企业微信推送")
            return True

        try:
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "content": self._format_markdown(announcements)
                },
            }

            resp = requests.post(
                settings.WECHAT_WEBHOOK_URL,
                json=payload,
                timeout=15,
            )
            result = resp.json()

            if result.get("errcode") == 0:
                logger.info(f"企业微信推送成功，共 {len(announcements)} 条公告")
                return True
            else:
                logger.error(
                    f"企业微信推送失败: errcode={result.get('errcode')}, "
                    f"errmsg={result.get('errmsg')}"
                )
                return False
        except Exception as e:
            logger.error(f"企业微信推送异常: {e}")
            return False

    def _format_markdown(self, announcements: List[Announcement]) -> str:
        """将公告列表格式化为 Markdown 消息"""
        lines = [
            f"## 政府网站新公告通知 ({len(announcements)} 条)",
            "",
        ]
        for i, ann in enumerate(announcements, 1):
            date_str = ann.publish_date.strftime("%Y-%m-%d") if ann.publish_date else "未知"
            lines.append(
                f"**{i}. [{ann.title}]({ann.url})**\n"
                f"> 发布日期: {date_str} | 来源: {ann.source.value}"
            )
            lines.append("")

        return "\n".join(lines)
