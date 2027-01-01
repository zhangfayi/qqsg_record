from datetime import date
from typing import Optional

from pydantic import BaseModel


class LingzhuCreate(BaseModel):
    """新增灵珠接口接收的 JSON 结构。"""
    name: str
    color: Optional[str] = None
    type: Optional[str] = None
    description: str
    price: float
    record_date: Optional[date] = None


class LingzhuResponse(BaseModel):
    """灵珠接口返回给浏览器的 JSON 结构。"""
    id: int
    name: str
    color: Optional[str] = None
    type: Optional[str] = None
    description: str
    price: float
    record_date: date

    class Config:
        from_attributes = True
