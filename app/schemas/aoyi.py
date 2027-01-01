from datetime import date
from typing import Optional

from pydantic import BaseModel


class AoyiCreate(BaseModel):
    """新增奥义接口接收的 JSON 结构。"""
    name: str
    level: Optional[int] = None
    color: Optional[str] = None
    experience: Optional[str] = None
    talent_value: Optional[float] = None
    talent_points: int
    physical_damage_aptitude: Optional[float] = None
    physical_damage: Optional[float] = None
    magic_damage_aptitude: Optional[float] = None
    magic_damage: Optional[float] = None
    physical_defense_aptitude: Optional[float] = None
    physical_defense: Optional[float] = None
    magic_defense_aptitude: Optional[float] = None
    magic_defense: Optional[float] = None
    skill_1: Optional[str] = None
    skill_2: Optional[str] = None
    skill_3: Optional[str] = None
    skill_4: Optional[str] = None
    skill_5: Optional[str] = None
    skill_6: Optional[str] = None
    skill_7: Optional[str] = None
    skill_8: Optional[str] = None
    skill_9: Optional[str] = None
    skill_10: Optional[str] = None
    skill_11: Optional[str] = None
    skill_12: Optional[str] = None
    skill_13: Optional[str] = None
    skill_14: Optional[str] = None
    skill_15: Optional[str] = None
    price: float
    record_date: Optional[date] = None


class AoyiResponse(BaseModel):
    """奥义接口返回给浏览器的 JSON 结构。"""
    id: int
    name: str
    level: Optional[int] = None
    color: Optional[str] = None
    experience: Optional[str] = None
    talent_value: Optional[float] = None
    talent_points: int
    physical_damage_aptitude: Optional[float] = None
    physical_damage: Optional[float] = None
    magic_damage_aptitude: Optional[float] = None
    magic_damage: Optional[float] = None
    physical_defense_aptitude: Optional[float] = None
    physical_defense: Optional[float] = None
    magic_defense_aptitude: Optional[float] = None
    magic_defense: Optional[float] = None
    skill_1: Optional[str] = None
    skill_2: Optional[str] = None
    skill_3: Optional[str] = None
    skill_4: Optional[str] = None
    skill_5: Optional[str] = None
    skill_6: Optional[str] = None
    skill_7: Optional[str] = None
    skill_8: Optional[str] = None
    skill_9: Optional[str] = None
    skill_10: Optional[str] = None
    skill_11: Optional[str] = None
    skill_12: Optional[str] = None
    skill_13: Optional[str] = None
    skill_14: Optional[str] = None
    skill_15: Optional[str] = None
    price: float
    record_date: date

    class Config:
        from_attributes = True
