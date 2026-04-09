"""
钉钉通知 - 通过 Webhook + 签名验证发送 Markdown 格式消息
"""

import hashlib
import hmac
import base64
import json
import logging
import time
import urllib.parse
from typing import List

import requests

from src.notifiers.base import BaseNotifier
from src.models.announcement import Announcement
from config.settings import settings

logger = logging.getLogger(__name__)


class DingtalkNotifier(BaseNotifier):
    """钉钉机器人 Webhook 通知（支持签名）"""

    def get_name(self) -> str:
        return "钉钉"

    def is_configured(self) -> bool:
        return bool(settings.DINGTALK_WEBHOOK_URL)

    def send(self, announcements: List[Announcement]) -> bool:
        if not self.is_configured():
            logger.info("钉钉通知未配置，跳过")
            return True

        if not announcements:
            logger.info("无新公告，跳过钉钉推送")
            return True

        try:
            webhook_url = self._build_signed_url()
            payload = {
                "msgtype": "markdown",
                "markdown": {
                    "title": f"政府公告：{len(announcements)} 条新公告",
                    "text": self._format_markdown(announcements),
                },
            }

            resp = requests.post(webhook_url, json=payload, timeout=15)
            result = resp.json()

            if result.get("errcode") == 0:
                logger.info(f"钉钉推送成功，共 {len(announcements)} 条公告")
                return True
            else:
                logger.error(
                    f"钉钉推送失败: errcode={result.get('errcode')}, "
                    f"errmsg={result.get('errmsg')}"
                )
                return False
        except Exception as e:
            logger.error(f"钉钉推送异常: {e}")
            return False

    def _build_signed_url(self) -> str:
        """构建带签名的 Webhook URL"""
        url = settings.DINGTALK_WEBHOOK_URL

        if not settings.DINGTALK_SECRET:
            return url

        timestamp = str(int(time.time() * 1000))
        string_to_sign = f"{timestamp}\n{settings.DINGTALK_SECRET}"
        hmac_code = hmac.new(
            settings.DINGTALK_SECRET.encode("utf-8"),
            string_to_sign.encode("utf-8"),
            digestmod=hashlib.sha256,
        ).digest()
        sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))

        separator = "&" if "?" in url else "?"
        return f"{url}{separator}timestamp={timestamp}&sign={sign}"

    def _format_markdown(self, announcements: List[Announcement]) -> str:
        """将公告列表格式化为 Markdown 文本"""
        lines = [f"## 政府网站新公告通知 ({len(announcements)} 条)", ""]
        for i, ann in enumerate(announcements, 1):
            date_str = ann.publish_date.strftime("%Y-%m-%d") if ann.publish_date else "未知"
            lines.append(
                f"**{i}. {ann.title}**\n"
                f"> 发布日期: {date_str} | 来源: {ann.source.value}\n"
                f"> [查看详情]({ann.url})"
            )
            lines.append("")
        return "\n".join(lines)
