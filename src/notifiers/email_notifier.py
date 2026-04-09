"""
邮件通知 - 通过 SMTP SSL 发送 HTML 格式邮件
"""

import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate
from typing import List

from src.notifiers.base import BaseNotifier
from src.models.announcement import Announcement
from config.settings import settings

logger = logging.getLogger(__name__)


class EmailNotifier(BaseNotifier):
    """邮件通知渠道 (SMTP SSL)"""

    def get_name(self) -> str:
        return "邮件"

    def is_configured(self) -> bool:
        return bool(
            settings.SMTP_HOST
            and settings.SMTP_USER
            and settings.SMTP_PASSWORD
            and settings.EMAIL_RECIPIENT
        )

    def send(self, announcements: List[Announcement]) -> bool:
        if not self.is_configured():
            logger.info("邮件通知未配置，跳过")
            return True

        if not announcements:
            logger.info("无新公告，跳过邮件发送")
            return True

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"【政府公告】发现 {len(announcements)} 条新公告"
            msg["From"] = settings.SMTP_USER
            msg["To"] = settings.EMAIL_RECIPIENT
            msg["Date"] = formatdate(localtime=True)

            html_content = self._format_html(announcements)
            msg.attach(MIMEText(html_content, "html", "utf-8"))

            with smtplib.SMTP_SSL(
                settings.SMTP_HOST, settings.SMTP_PORT, timeout=30
            ) as server:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.sendmail(
                    settings.SMTP_USER,
                    settings.EMAIL_RECIPIENT.split(","),
                    msg.as_string(),
                )

            logger.info(f"邮件发送成功，共 {len(announcements)} 条公告")
            return True
        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False

    def _format_html(self, announcements: List[Announcement]) -> str:
        """将公告列表格式化为 HTML 表格"""
        rows = ""
        for ann in announcements:
            date_str = ann.publish_date.strftime("%Y-%m-%d") if ann.publish_date else "未知"
            rows += f"""
            <tr>
                <td><a href="{ann.url}">{self._escape(ann.title)}</a></td>
                <td>{date_str}</td>
                <td>{ann.source.value}</td>
            </tr>"""

        return f"""
        <html>
        <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;">
        <h2 style="color:#333;">政府网站新公告通知</h2>
        <p>共发现 <strong>{len(announcements)}</strong> 条新公告：</p>
        <table border="1" cellpadding="8" cellspacing="0" style="border-collapse:collapse; width:100%;">
            <tr style="background-color:#f5f5f5;">
                <th style="text-align:left;">标题</th>
                <th style="text-align:left;">发布日期</th>
                <th style="text-align:left;">来源</th>
            </tr>
            {rows}
        </table>
        <p style="color:#999; font-size:12px; margin-top:20px;">
            此邮件由政府公告爬取与通知服务自动发送
        </p>
        </body>
        </html>
        """

    @staticmethod
    def _escape(text: str) -> str:
        """HTML 转义"""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )
