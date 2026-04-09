"""
HTTP 客户端 - 封装 requests.Session，提供重试、编码检测、反爬等能力
"""

import logging
import random
import time
from typing import Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

# User-Agent 轮换池
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.2 Safari/605.1.15",
]


class HttpClient:
    """HTTP 客户端，支持重试、UA 轮换、编码检测、SSL 配置等"""

    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        verify_ssl: bool = True,
        request_interval: float = 1.0,
    ):
        self.timeout = timeout
        self.max_retries = max_retries
        self.verify_ssl = verify_ssl
        self.request_interval = request_interval
        self._session = self._create_session()
        self._last_request_time: float = 0

    def _create_session(self) -> requests.Session:
        """创建配置好的 requests.Session"""
        session = requests.Session()

        # 重试策略：指数退避
        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=1,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET", "HEAD"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def get_random_user_agent(self) -> str:
        """从 UA 池中随机选择一个"""
        return random.choice(USER_AGENTS)

    def _wait_if_needed(self):
        """请求间隔控制"""
        if self._last_request_time > 0:
            elapsed = time.time() - self._last_request_time
            if elapsed < self.request_interval:
                time.sleep(self.request_interval - elapsed)
        self._last_request_time = time.time()

    def get(self, url: str, **kwargs) -> requests.Response:
        """
        发送 GET 请求，自动处理重试、编码、UA 等

        Args:
            url: 目标 URL
            **kwargs: 额外请求参数

        Returns:
            requests.Response: 响应对象（已正确解码）
        """
        self._wait_if_needed()

        headers = kwargs.pop("headers", {})
        headers.setdefault("User-Agent", self.get_random_user_agent())
        headers.setdefault("Referer", url)

        kwargs.setdefault("timeout", self.timeout)
        kwargs.setdefault("verify", self.verify_ssl)
        kwargs["headers"] = headers

        try:
            response = self._session.get(url, **kwargs)
            # 自动检测编码并修正
            if response.encoding is None or response.encoding == "ISO-8859-1":
                detected = response.apparent_encoding
                if detected:
                    response.encoding = detected
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"请求失败 [{url}]: {e}")
            raise

    def close(self):
        """关闭 Session"""
        self._session.close()
