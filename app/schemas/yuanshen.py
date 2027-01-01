from pydantic import BaseModel
from datetime import date
from typing import Optional


class YuanshenCreate(BaseModel):
    """新增元神接口接收的 JSON 结构。"""
    name: str
    physical_attack_growth: Optional[str] = None
    magic_attack_growth: Optional[str] = None
    physical_defense_growth: Optional[str] = None
    magic_defense_growth: Optional[str] = None
    attack_match_growth: Optional[str] = None
    defense_match_growth: Optional[str] = None
    skill_1: Optional[str] = None
    skill_2: Optional[str] = None
    skill_3: Optional[str] = None
    skill_4: Optional[str] = None
    skill_5: Optional[str] = None
    special_1: Optional[str] = None
    special_2: Optional[str] = None
    special_3: Optional[str] = None
    fusion: Optional[int] = None
    level: Optional[int] = None
    tier: Optional[int] = None
    rating: Optional[str] = None
    luck: Optional[int] = None
    four_symbol: Optional[str] = None
    remaining_points: Optional[int] = None
    essence: Optional[int] = None
    total_fusion: Optional[int] = None
    physical_attack_growth_value: Optional[float] = None
    magic_attack_growth_value: Optional[float] = None
    physical_defense_growth_value: Optional[float] = None
    magic_defense_growth_value: Optional[float] = None
    attack_match_growth_value: Optional[float] = None
    defense_match_growth_value: Optional[float] = None
    physical_attack_percent: Optional[float] = None
    magic_attack_percent: Optional[float] = None
    physical_defense_percent: Optional[float] = None
    magic_defense_percent: Optional[float] = None
    attack_match_percent: Optional[float] = None
    defense_match_percent: Optional[float] = None
    physical_attack_base_points: Optional[float] = None
    magic_attack_base_points: Optional[float] = None
    physical_defense_base_points: Optional[float] = None
    magic_defense_base_points: Optional[float] = None
    attack_match_base_points: Optional[float] = None
    defense_match_base_points: Optional[float] = None
    physical_attack_extra_points: Optional[float] = None
    magic_attack_extra_points: Optional[float] = None
    physical_defense_extra_points: Optional[float] = None
    magic_defense_extra_points: Optional[float] = None
    attack_match_extra_points: Optional[float] = None
    defense_match_extra_points: Optional[float] = None
    physical_attack_pill: Optional[float] = None
    magic_attack_pill: Optional[float] = None
    physical_defense_pill: Optional[float] = None
    magic_defense_pill: Optional[float] = None
    physical_attack_rating: Optional[str] = None
    magic_attack_rating: Optional[str] = None
    physical_defense_rating: Optional[str] = None
    magic_defense_rating: Optional[str] = None
    attack_match_rating: Optional[str] = None
    defense_match_rating: Optional[str] = None
    price: float
    record_date: Optional[date] = None


class YuanshenResponse(BaseModel):
    """元神接口返回给浏览器的 JSON 结构。"""
    id: int
    name: str
    physical_attack_growth: Optional[str] = None
    magic_attack_growth: Optional[str] = None
    physical_defense_growth: Optional[str] = None
    magic_defense_growth: Optional[str] = None
    attack_match_growth: Optional[str] = None
    defense_match_growth: Optional[str] = None
    skill_1: Optional[str] = None
    skill_2: Optional[str] = None
    skill_3: Optional[str] = None
    skill_4: Optional[str] = None
    skill_5: Optional[str] = None
    special_1: Optional[str] = None
    special_2: Optional[str] = None
    special_3: Optional[str] = None
    fusion: Optional[int] = None
    level: Optional[int] = None
    tier: Optional[int] = None
    rating: Optional[str] = None
    luck: Optional[int] = None
    four_symbol: Optional[str] = None
    remaining_points: Optional[int] = None
    essence: Optional[int] = None
    total_fusion: Optional[int] = None
    physical_attack_growth_value: Optional[float] = None
    magic_attack_growth_value: Optional[float] = None
    physical_defense_growth_value: Optional[float] = None
    magic_defense_growth_value: Optional[float] = None
    attack_match_growth_value: Optional[float] = None
    defense_match_growth_value: Optional[float] = None
    physical_attack_percent: Optional[float] = None
    magic_attack_percent: Optional[float] = None
    physical_defense_percent: Optional[float] = None
    magic_defense_percent: Optional[float] = None
    attack_match_percent: Optional[float] = None
    defense_match_percent: Optional[float] = None
    physical_attack_base_points: Optional[float] = None
    magic_attack_base_points: Optional[float] = None
    physical_defense_base_points: Optional[float] = None
    magic_defense_base_points: Optional[float] = None
    attack_match_base_points: Optional[float] = None
    defense_match_base_points: Optional[float] = None
    physical_attack_extra_points: Optional[float] = None
    magic_attack_extra_points: Optional[float] = None
    physical_defense_extra_points: Optional[float] = None
    magic_defense_extra_points: Optional[float] = None
    attack_match_extra_points: Optional[float] = None
    defense_match_extra_points: Optional[float] = None
    physical_attack_pill: Optional[float] = None
    magic_attack_pill: Optional[float] = None
    physical_defense_pill: Optional[float] = None
    magic_defense_pill: Optional[float] = None
    physical_attack_rating: Optional[str] = None
    magic_attack_rating: Optional[str] = None
    physical_defense_rating: Optional[str] = None
    magic_defense_rating: Optional[str] = None
    attack_match_rating: Optional[str] = None
    defense_match_rating: Optional[str] = None
    price: float
    record_date: date

    class Config:
        from_attributes = True
