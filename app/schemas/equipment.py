from pydantic import BaseModel
from datetime import date
from typing import Optional


class EquipmentCreate(BaseModel):
    """新增装备接口接收的 JSON 结构；Optional 表示前端可以不传。"""
    name: str
    level: Optional[int] = None
    job: str
    part: str
    quality: Optional[str] = None
    remodel_type: Optional[str] = None
    attack_min: Optional[int] = None
    attack_max: Optional[int] = None
    strength_min: Optional[int] = None
    strength_max: Optional[int] = None
    crit_min: Optional[int] = None
    crit_max: Optional[int] = None
    speed_min: Optional[int] = None
    speed_max: Optional[int] = None
    magic_attack_min: Optional[int] = None
    magic_attack_max: Optional[int] = None
    damage_bonus: Optional[int] = None
    remodel_attr: Optional[str] = None
    remodel_attr_level: Optional[int] = None
    four_damage: Optional[int] = None
    top_magic_defense: Optional[int] = None
    top_physical_defense: Optional[int] = None
    top_guard_resist_level: Optional[int] = None
    top_physical_defense_bonus: Optional[int] = None
    top_magic_defense_bonus: Optional[int] = None
    top_remodel_attr_level: Optional[int] = None
    top_four_symbol: Optional[int] = None
    helmet_physical_defense: Optional[int] = None
    helmet_magic_defense: Optional[int] = None
    helmet_constitution: Optional[int] = None
    helmet_physical_defense_bonus: Optional[int] = None
    helmet_magic_defense_bonus: Optional[int] = None
    helmet_remodel_attr: Optional[str] = None
    helmet_remodel_attr_level: Optional[int] = None
    helmet_four_symbol: Optional[int] = None
    glove_strength: Optional[int] = None
    glove_speed_resist_level: Optional[int] = None
    glove_damage_bonus: Optional[int] = None
    glove_crit_damage_level: Optional[int] = None
    glove_four_symbol: Optional[int] = None
    bottom_physical_defense: Optional[int] = None
    bottom_magic_defense: Optional[int] = None
    bottom_constitution: Optional[int] = None
    bottom_physical_defense_bonus: Optional[int] = None
    bottom_magic_defense_bonus: Optional[int] = None
    bottom_fairy_spell_level: Optional[int] = None
    bottom_four_symbol: Optional[int] = None
    shoe_speed: Optional[int] = None
    shoe_jump: Optional[int] = None
    shoe_evasion: Optional[int] = None
    shoe_remodel_attr: Optional[str] = None
    shoe_bind_level: Optional[int] = None
    shoe_four_symbol: Optional[int] = None
    mask_explosion_hole: Optional[int] = None
    accessory_strength: Optional[int] = None
    accessory_explosion_hole: Optional[int] = None
    accessory_speed: Optional[int] = None
    accessory_jump: Optional[int] = None
    wing_explosion_hole: Optional[int] = None
    talisman_explosion_hole: Optional[int] = None
    talisman_note: Optional[int] = None
    enhance_level: Optional[int] = None
    open_holes: Optional[int] = None
    hole_status: Optional[str] = None
    prestige: Optional[int] = None
    old_prestige: Optional[int] = None
    inlay: Optional[str] = None
    creator: Optional[str] = None
    life: Optional[int] = None
    skill_attr_name: Optional[str] = None
    skill_attr_level: Optional[int] = None
    riyue_skill_level: Optional[int] = None
    base_hit: Optional[int] = None
    intelligence: Optional[int] = None
    yao_resist_level: Optional[int] = None
    stamina: Optional[int] = None
    agility: Optional[int] = None
    blood_bonus: Optional[int] = None
    xuanli_bonus: Optional[int] = None
    remodel_hit: Optional[int] = None
    ningshen_level: Optional[int] = None
    raw_basic_attrs: Optional[str] = None
    raw_remodel_attrs: Optional[str] = None
    raw_main_attr: Optional[str] = None
    price: float
    record_date: Optional[date] = None


class EquipmentResponse(BaseModel):
    """装备接口返回给浏览器的 JSON 结构。"""
    id: int
    name: str
    level: int
    job: str
    part: str
    quality: str
    remodel_type: Optional[str] = None
    attack_min: Optional[int] = None
    attack_max: Optional[int] = None
    strength_min: Optional[int] = None
    strength_max: Optional[int] = None
    crit_min: Optional[int] = None
    crit_max: Optional[int] = None
    speed_min: Optional[int] = None
    speed_max: Optional[int] = None
    magic_attack_min: Optional[int] = None
    magic_attack_max: Optional[int] = None
    damage_bonus: Optional[int] = None
    remodel_attr: Optional[str] = None
    remodel_attr_level: Optional[int] = None
    four_damage: Optional[int] = None
    top_magic_defense: Optional[int] = None
    top_physical_defense: Optional[int] = None
    top_guard_resist_level: Optional[int] = None
    top_physical_defense_bonus: Optional[int] = None
    top_magic_defense_bonus: Optional[int] = None
    top_remodel_attr_level: Optional[int] = None
    top_four_symbol: Optional[int] = None
    helmet_physical_defense: Optional[int] = None
    helmet_magic_defense: Optional[int] = None
    helmet_constitution: Optional[int] = None
    helmet_physical_defense_bonus: Optional[int] = None
    helmet_magic_defense_bonus: Optional[int] = None
    helmet_remodel_attr: Optional[str] = None
    helmet_remodel_attr_level: Optional[int] = None
    helmet_four_symbol: Optional[int] = None
    glove_strength: Optional[int] = None
    glove_speed_resist_level: Optional[int] = None
    glove_damage_bonus: Optional[int] = None
    glove_crit_damage_level: Optional[int] = None
    glove_four_symbol: Optional[int] = None
    bottom_physical_defense: Optional[int] = None
    bottom_magic_defense: Optional[int] = None
    bottom_constitution: Optional[int] = None
    bottom_physical_defense_bonus: Optional[int] = None
    bottom_magic_defense_bonus: Optional[int] = None
    bottom_fairy_spell_level: Optional[int] = None
    bottom_four_symbol: Optional[int] = None
    shoe_speed: Optional[int] = None
    shoe_jump: Optional[int] = None
    shoe_evasion: Optional[int] = None
    shoe_remodel_attr: Optional[str] = None
    shoe_bind_level: Optional[int] = None
    shoe_four_symbol: Optional[int] = None
    mask_explosion_hole: Optional[int] = None
    accessory_strength: Optional[int] = None
    accessory_explosion_hole: Optional[int] = None
    accessory_speed: Optional[int] = None
    accessory_jump: Optional[int] = None
    wing_explosion_hole: Optional[int] = None
    talisman_explosion_hole: Optional[int] = None
    talisman_note: Optional[int] = None
    enhance_level: Optional[int] = None
    open_holes: Optional[int] = None
    hole_status: Optional[str] = None
    prestige: Optional[int] = None
    old_prestige: Optional[int] = None
    inlay: Optional[str] = None
    creator: Optional[str] = None
    life: Optional[int] = None
    skill_attr_name: Optional[str] = None
    skill_attr_level: Optional[int] = None
    riyue_skill_level: Optional[int] = None
    base_hit: Optional[int] = None
    intelligence: Optional[int] = None
    yao_resist_level: Optional[int] = None
    stamina: Optional[int] = None
    agility: Optional[int] = None
    blood_bonus: Optional[int] = None
    xuanli_bonus: Optional[int] = None
    remodel_hit: Optional[int] = None
    ningshen_level: Optional[int] = None
    raw_basic_attrs: Optional[str] = None
    raw_remodel_attrs: Optional[str] = None
    raw_main_attr: Optional[str] = None
    price: float
    record_date: date

    class Config:
        from_attributes = True


class EquipmentQuery(BaseModel):
    """装备查询条件合集，目前主要作为字段说明保留。"""
    name: Optional[str] = None
    level: Optional[int] = None
    job: Optional[str] = None
    part: Optional[str] = None
    quality: Optional[str] = None
    remodel_type: Optional[str] = None
    attack: Optional[int] = None
    strength: Optional[int] = None
    crit: Optional[int] = None
    speed: Optional[int] = None
    magic_attack: Optional[int] = None
    damage_bonus: Optional[int] = None
    remodel_attr: Optional[str] = None
    remodel_attr_level: Optional[int] = None
    four_damage: Optional[int] = None
    top_magic_defense: Optional[int] = None
    top_physical_defense: Optional[int] = None
    top_guard_resist_level: Optional[int] = None
    top_physical_defense_bonus: Optional[int] = None
    top_magic_defense_bonus: Optional[int] = None
    top_remodel_attr_level: Optional[int] = None
    top_four_symbol: Optional[int] = None
    helmet_physical_defense: Optional[int] = None
    helmet_magic_defense: Optional[int] = None
    helmet_constitution: Optional[int] = None
    helmet_physical_defense_bonus: Optional[int] = None
    helmet_magic_defense_bonus: Optional[int] = None
    helmet_remodel_attr: Optional[str] = None
    helmet_remodel_attr_level: Optional[int] = None
    helmet_four_symbol: Optional[int] = None
    glove_strength: Optional[int] = None
    glove_speed_resist_level: Optional[int] = None
    glove_damage_bonus: Optional[int] = None
    glove_crit_damage_level: Optional[int] = None
    glove_four_symbol: Optional[int] = None
    bottom_physical_defense: Optional[int] = None
    bottom_magic_defense: Optional[int] = None
    bottom_constitution: Optional[int] = None
    bottom_physical_defense_bonus: Optional[int] = None
    bottom_magic_defense_bonus: Optional[int] = None
    bottom_fairy_spell_level: Optional[int] = None
    bottom_four_symbol: Optional[int] = None
    shoe_speed: Optional[int] = None
    shoe_jump: Optional[int] = None
    shoe_evasion: Optional[int] = None
    shoe_remodel_attr: Optional[str] = None
    shoe_bind_level: Optional[int] = None
    shoe_four_symbol: Optional[int] = None
    mask_explosion_hole: Optional[int] = None
    accessory_strength: Optional[int] = None
    accessory_explosion_hole: Optional[int] = None
    accessory_speed: Optional[int] = None
    accessory_jump: Optional[int] = None
    wing_explosion_hole: Optional[int] = None
    talisman_explosion_hole: Optional[int] = None
    talisman_note: Optional[int] = None
    enhance_level: Optional[int] = None
    open_holes: Optional[int] = None
    hole_status: Optional[str] = None
    prestige: Optional[int] = None
    old_prestige: Optional[int] = None
    inlay: Optional[str] = None
    creator: Optional[str] = None
    life: Optional[int] = None
    skill_attr_name: Optional[str] = None
    skill_attr_level: Optional[int] = None
    riyue_skill_level: Optional[int] = None
    base_hit: Optional[int] = None
    intelligence: Optional[int] = None
    yao_resist_level: Optional[int] = None
    stamina: Optional[int] = None
    agility: Optional[int] = None
    blood_bonus: Optional[int] = None
    xuanli_bonus: Optional[int] = None
    remodel_hit: Optional[int] = None
    ningshen_level: Optional[int] = None
