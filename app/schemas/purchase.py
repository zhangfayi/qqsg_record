from datetime import date
from typing import Optional

from pydantic import BaseModel


class PurchaseCreate(BaseModel):
    """新增购买快照接口接收的 JSON 结构。"""
    source_module: str
    source_record_id: Optional[int] = None
    item_name: str
    item_summary: str
    price: float
    quantity: int = 1
    purchase_date: Optional[date] = None
    seller: Optional[str] = None
    note: Optional[str] = None


class PurchaseResponse(BaseModel):
    """购买历史接口返回给浏览器的 JSON 结构。"""
    id: int
    source_module: str
    source_record_id: Optional[int] = None
    item_name: str
    item_summary: str
    price: float
    quantity: int
    purchase_date: date
    seller: Optional[str] = None
    note: Optional[str] = None

    class Config:
        from_attributes = True
