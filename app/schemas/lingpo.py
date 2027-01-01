from datetime import date
from typing import Optional

from pydantic import BaseModel


class LingpoCreate(BaseModel):
    """新增灵魄接口接收的 JSON 结构。"""
    type: str
    name: str
    color: str
    level: int
    advanced: int
    opened: int
    opened_attr: Optional[str] = None
    experience: Optional[int] = None
    effect: Optional[str] = None
    price: float
    record_date: Optional[date] = None


class LingpoResponse(BaseModel):
    """灵魄接口返回给浏览器的 JSON 结构。"""
    id: int
    type: str
    name: str
    color: str
    level: int
    advanced: int
    opened: int
    opened_attr: Optional[str] = None
    experience: Optional[int] = None
    effect: Optional[str] = None
    price: float
    record_date: date

    class Config:
        from_attributes = True
