from datetime import date
from typing import Optional

from pydantic import BaseModel


class OtherItemCreate(BaseModel):
    """新增普通物品接口接收的 JSON 结构。"""
    name: str
    description: str
    price: float
    record_date: Optional[date] = None


class OtherItemResponse(BaseModel):
    """普通物品接口返回给浏览器的 JSON 结构。"""
    id: int
    name: str
    description: str
    price: float
    record_date: date

    class Config:
        from_attributes = True
