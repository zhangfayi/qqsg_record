from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class OptionItemCreate(BaseModel):
    """单个自定义下拉选项。"""
    module: str
    field: str
    value: str
    meta: Optional[str] = None


class OptionItemBulkCreate(BaseModel):
    """批量保存接口的外层 JSON；items 中可以携带多个选项。"""
    items: List[OptionItemCreate]


class OptionItemResponse(BaseModel):
    """自定义选项接口返回给浏览器的 JSON 结构。"""
    id: int
    module: str
    field: str
    value: str
    meta: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
