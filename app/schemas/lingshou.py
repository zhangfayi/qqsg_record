from datetime import date
from typing import Optional

from pydantic import BaseModel


class LingshouCreate(BaseModel):
    """新增灵兽接口接收的 JSON 结构。"""
    type: str
    grade: str
    name: str
    level: Optional[int] = None
    experience: Optional[int] = None
    max_level: Optional[int] = None
    mutation_effect: Optional[str] = None
    mutation_color: Optional[str] = None
    mutation_color_code: Optional[str] = None
    name_color_code: Optional[str] = None
    raw_attrs: Optional[str] = None
    skill_1: Optional[str] = None
    skill_level_1: Optional[int] = None
    skill_2: Optional[str] = None
    skill_level_2: Optional[int] = None
    skill_3: Optional[str] = None
    skill_level_3: Optional[int] = None
    skill_4: Optional[str] = None
    skill_level_4: Optional[int] = None
    price: float
    record_date: Optional[date] = None


class LingshouResponse(BaseModel):
    """灵兽接口返回给浏览器的 JSON 结构。"""
    id: int
    type: str
    grade: str
    name: str
    level: Optional[int] = None
    experience: Optional[int] = None
    max_level: Optional[int] = None
    mutation_effect: Optional[str] = None
    mutation_color: Optional[str] = None
    mutation_color_code: Optional[str] = None
    name_color_code: Optional[str] = None
    raw_attrs: Optional[str] = None
    skill_1: Optional[str] = None
    skill_level_1: Optional[int] = None
    skill_2: Optional[str] = None
    skill_level_2: Optional[int] = None
    skill_3: Optional[str] = None
    skill_level_3: Optional[int] = None
    skill_4: Optional[str] = None
    skill_level_4: Optional[int] = None
    price: float
    record_date: date

    class Config:
        from_attributes = True
