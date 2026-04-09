"""
JSON 文件存储 - 基于文件的轻量级公告去重持久化方案
存储已处理的公告 ID 集合，支持增量检测
"""

import json
import logging
import os
from pathlib import Path
from typing import Set

logger = logging.getLogger(__name__)


class JsonStorage:
    """基于 JSON 文件的公告存储，用于增量去重检测"""

    def __init__(self, storage_path: str = "data/announcements.json"):
        self.storage_path = Path(storage_path)
        self._processed_ids: Set[str] = set()
        self._load()

    def _ensure_dir(self):
        """确保存储目录存在"""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self):
        """从文件加载已处理 ID 集合"""
        if not self.storage_path.exists():
            logger.info(f"存储文件不存在，将创建新文件: {self.storage_path}")
            self._ensure_dir()
            self._save()
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._processed_ids = set(data.get("processed_ids", []))
            logger.info(
                f"加载存储文件成功，已处理 {len(self._processed_ids)} 条公告"
            )
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"加载存储文件失败: {e}，使用空集合")
            self._processed_ids = set()

    def _save(self):
        """立即写入磁盘"""
        self._ensure_dir()
        try:
            data = {"processed_ids": list(self._processed_ids)}
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            # 强制刷盘
            f.flush()
            os.fsync(f.fileno())
        except IOError as e:
            logger.error(f"保存存储文件失败: {e}")

    def is_processed(self, unique_id: str) -> bool:
        """
        检查公告是否已被处理

        Args:
            unique_id: 公告唯一标识（source:url 格式）

        Returns:
            bool: 已处理返回 True，否则 False
        """
        return unique_id in self._processed_ids

    def mark_as_processed(self, unique_id: str):
        """
        标记公告为已处理并立即持久化

        Args:
            unique_id: 公告唯一标识
        """
        if unique_id not in self._processed_ids:
            self._processed_ids.add(unique_id)
            self._save()
            logger.debug(f"标记已处理: {unique_id}")

    def get_processed_count(self) -> int:
        """返回已处理的公告总数"""
        return len(self._processed_ids)
