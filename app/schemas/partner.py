from datetime import date
from typing import Optional

from pydantic import BaseModel


class PartnerCreate(BaseModel):
    """新增子女成本快照接口接收的 JSON 结构。"""
    name: str
    level_cost: float = 0
    marrow_cost: float = 0
    active_skill_cost: float = 0
    passive_open_cost: float = 0
    passive_class_cost: float = 0
    passive_skill_cost: float = 0
    total_cost: Optional[float] = None
    discount: Optional[float] = None
    discounted_total_cost: Optional[float] = None
    level_detail: Optional[str] = None
    marrow_detail: Optional[str] = None
    active_skill_detail: Optional[str] = None
    passive_skill_detail: Optional[str] = None
    note: Optional[str] = None
    record_date: Optional[date] = None


class PartnerResponse(BaseModel):
    """子女成本接口返回给浏览器的 JSON 结构。"""
    id: int
    name: str
    level_cost: float
    marrow_cost: float
    active_skill_cost: float
    passive_open_cost: Optional[float] = 0
    passive_class_cost: Optional[float] = 0
    passive_skill_cost: float
    total_cost: float
    discount: Optional[float]
    discounted_total_cost: Optional[float]
    level_detail: Optional[str]
    marrow_detail: Optional[str]
    active_skill_detail: Optional[str]
    passive_skill_detail: Optional[str]
    note: Optional[str]
    record_date: date

    class Config:
        from_attributes = True
