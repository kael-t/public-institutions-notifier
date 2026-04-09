"""
手机推送通知 - 支持 Server酱 和 Bark 两种后端
根据已配置的凭证自动判断使用哪种后端
"""

import logging
from typing import List

import requests

from src.notifiers.base import BaseNotifier
from src.models.announcement import Announcement
from config.settings import settings

logger = logging.getLogger(__name__)


class PushNotifier(BaseNotifier):
    """手机推送通知（Server酱 / Bark）"""

    def get_name(self) -> str:
        if settings.SERVERCHAN_SENDKEY:
            return "Server酱"
        elif settings.BARK_URL:
            return "Bark"
        return "手机推送"

    def is_configured(self) -> bool:
        return bool(settings.SERVERCHAN_SENDKEY or settings.BARK_URL)

    def send(self, announcements: List[Announcement]) -> bool:
        if not self.is_configured():
            logger.info("手机推送未配置，跳过")
            return True

        if not announcements:
            logger.info("无新公告，跳过手机推送")
            return True

        # 根据配置自动选择后端
        if settings.SERVERCHAN_SENDKEY:
            return self._send_via_serverchan(announcements)
        elif settings.BARK_URL:
            return self._send_via_bark(announcements)

        logger.warning("手机推送：无可用的后端配置")
        return False

    def _send_via_serverchan(self, announcements: List[Announcement]) -> bool:
        """通过 Server酱 推送"""
        try:
            title = f"政府公告：{len(announcements)} 条新公告"
            content = self._format_text(announcements)

            resp = requests.post(
                f"https://sctapi.ftqq.com/{settings.SERVERCHAN_SENDKEY}.send",
                data={"title": title, "desp": content},
                timeout=15,
            )

            result = resp.json()
            if result.get("code") == 0:
                logger.info(f"Server酱 推送成功，共 {len(announcements)} 条公告")
                return True
            else:
                logger.error(f"Server酱 推送失败: {result.get('message')}")
                return False
        except Exception as e:
            logger.error(f"Server酱 推送异常: {e}")
            return False

    def _send_via_bark(self, announcements: List[Announcement]) -> bool:
        """通过 Bark 推送"""
        try:
            title = f"政府公告:{len(announcements)}条新公告"
            body = "; ".join([a.title for a in announcements[:5]])
            if len(announcements) > 5:
                body += f" ...等{len(announcements)}条"

            url = f"{settings.BARK_URL.rstrip('/')}/{title}/{body}"
            resp = requests.get(url, timeout=15)

            if resp.status_code == 200 and resp.json().get("code") == 200:
                logger.info(f"Bark 推送成功，共 {len(announcements)} 条公告")
                return True
            else:
                logger.error(f"Bark 推送失败: status={resp.status_code}, body={resp.text}")
                return False
        except Exception as e:
            logger.error(f"Bark 推送异常: {e}")
            return False

    @staticmethod
    def _format_text(announcements: List[Announcement]) -> str:
        """将公告列表格式化纯文本"""
        lines = [f"### 政府网站新公告通知 ({len(announcements)} 条)\n"]
        for i, ann in enumerate(announcements, 1):
            date_str = ann.publish_date.strftime("%Y-%m-%d") if ann.publish_date else "未知"
            lines.append(
                f"**{i}. {ann.title}**\n"
                f"- 日期: {date_str}\n"
                f"- 来源: {ann.source.value}\n"
                f"- 链接: {ann.url}\n"
            )
        return "\n".join(lines)
