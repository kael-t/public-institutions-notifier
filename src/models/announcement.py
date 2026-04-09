"""
公告数据模型 - 使用 Pydantic 定义公告的数据结构和验证规则
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class AnnouncementSource(str, Enum):
    """公告来源枚举，可扩展更多来源"""
    PANYU_GOV = "panyu_gov"


class Announcement(BaseModel):
    """公告数据模型"""

    title: str = Field(..., description="公告标题")
    url: str = Field(..., description="公告链接")
    publish_date: datetime = Field(..., description="发布日期")
    source: AnnouncementSource = Field(..., description="来源网站")
    summary: Optional[str] = Field(None, description="摘要内容")

    @property
    def unique_id(self) -> str:
        """生成唯一标识，用于去重（基于来源 + URL）"""
        return f"{self.source.value}:{self.url}"

    model_config = {
        "json_encoders": {datetime: lambda v: v.isoformat()}
    }
