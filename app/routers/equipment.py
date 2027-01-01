from fastapi import APIRouter, Depends, Query, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import json
import os

from app.database import get_db
from app.models.equipment import Equipment
from app.schemas.equipment import EquipmentCreate, EquipmentResponse
from app.services.equipment_ocr import parse_equipment_ocr, run_ocr

router = APIRouter(prefix="/equipment", tags=["equipment"])

# 路由层接收 HTTP 请求、做业务校验，再调用数据库或 Service。
# 装备目录文件名历史上带有一个前导空格，因此这里保留真实文件名。
EQUIPMENT_JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), " equipment.json")


@router.get("/names", response_model=List[str])
def get_equipment_names():
    try:
        with open(EQUIPMENT_JSON_PATH, "r", encoding="utf-8") as f:
            equipment_list = json.load(f)
        names = list(set(item["name"] for item in equipment_list))
        names.sort()
        return names
    except Exception:
        return []


@router.get("/catalog")
def get_equipment_catalog(db: Session = Depends(get_db)):
    try:
        with open(EQUIPMENT_JSON_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)
    except Exception:
        catalog = []

    names = {str(item.get("name", "")).strip() for item in catalog}
    db_items = (
        db.query(Equipment.name, Equipment.level, Equipment.job, Equipment.part)
        .filter(Equipment.name.isnot(None), Equipment.name != "")
        .distinct()
        .all()
    )
    for name, level, job, part in db_items:
        clean_name = str(name or "").strip()
        if not clean_name or clean_name in names:
            continue
        catalog.append({
            "name": clean_name,
            "level": level or 0,
            "job": job or "通用",
            "part": part or "",
        })
        names.add(clean_name)
    return catalog


@router.post("/ocr")
async def recognize_equipment_image(image: UploadFile = File(...)):
    """上传截图，调用 OCR Service 提取文字，再解析成前端表单可用字段。"""
    if image.content_type and not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="图片不能为空")
    if len(image_bytes) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="图片不能超过8MB")

    try:
        with open(EQUIPMENT_JSON_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)
    except Exception:
        catalog = []

    try:
        ocr_result = run_ocr(image_bytes)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    parsed = parse_equipment_ocr(ocr_result["raw_text"], catalog)
    return {
        "raw_text": ocr_result["raw_text"],
        "lines": ocr_result["lines"],
        "confidence": ocr_result["confidence"],
        "fields": parsed["fields"],
        "warnings": parsed["warnings"],
    }


@router.post("/", response_model=EquipmentResponse)
def create_equipment(equipment: EquipmentCreate, db: Session = Depends(get_db)):
    """新增装备价格记录：Schema 校验输入，Model 负责写入 equipment 表。"""
    if equipment.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    record_date = equipment.record_date or date.today()
    db_equipment = Equipment(
        name=equipment.name,
        level=equipment.level or 0,
        job=equipment.job,
        part=equipment.part,
        quality=equipment.quality or "无",
        remodel_type=equipment.remodel_type,
        attack_min=equipment.attack_min or 0,
        attack_max=equipment.attack_max or equipment.attack_min or 0,
        strength_min=equipment.strength_min,
        strength_max=equipment.strength_max or equipment.strength_min,
        crit_min=equipment.crit_min,
        crit_max=equipment.crit_max or equipment.crit_min,
        speed_min=equipment.speed_min,
        speed_max=equipment.speed_max or equipment.speed_min,
        magic_attack_min=equipment.magic_attack_min,
        magic_attack_max=equipment.magic_attack_max or equipment.magic_attack_min,
        damage_bonus=equipment.damage_bonus,
        remodel_attr=equipment.remodel_attr,
        remodel_attr_level=equipment.remodel_attr_level,
        four_damage=equipment.four_damage,
        top_magic_defense=equipment.top_magic_defense,
        top_physical_defense=equipment.top_physical_defense,
        top_guard_resist_level=equipment.top_guard_resist_level,
        top_physical_defense_bonus=equipment.top_physical_defense_bonus,
        top_magic_defense_bonus=equipment.top_magic_defense_bonus,
        top_remodel_attr_level=equipment.top_remodel_attr_level,
        top_four_symbol=equipment.top_four_symbol,
        helmet_physical_defense=equipment.helmet_physical_defense,
        helmet_magic_defense=equipment.helmet_magic_defense,
        helmet_constitution=equipment.helmet_constitution,
        helmet_physical_defense_bonus=equipment.helmet_physical_defense_bonus,
        helmet_magic_defense_bonus=equipment.helmet_magic_defense_bonus,
        helmet_remodel_attr=equipment.helmet_remodel_attr,
        helmet_remodel_attr_level=equipment.helmet_remodel_attr_level,
        helmet_four_symbol=equipment.helmet_four_symbol,
        glove_strength=equipment.glove_strength,
        glove_speed_resist_level=equipment.glove_speed_resist_level,
        glove_damage_bonus=equipment.glove_damage_bonus,
        glove_crit_damage_level=equipment.glove_crit_damage_level,
        glove_four_symbol=equipment.glove_four_symbol,
        bottom_physical_defense=equipment.bottom_physical_defense,
        bottom_magic_defense=equipment.bottom_magic_defense,
        bottom_constitution=equipment.bottom_constitution,
        bottom_physical_defense_bonus=equipment.bottom_physical_defense_bonus,
        bottom_magic_defense_bonus=equipment.bottom_magic_defense_bonus,
        bottom_fairy_spell_level=equipment.bottom_fairy_spell_level,
        bottom_four_symbol=equipment.bottom_four_symbol,
        shoe_speed=equipment.shoe_speed,
        shoe_jump=equipment.shoe_jump,
        shoe_evasion=equipment.shoe_evasion,
        shoe_remodel_attr=equipment.shoe_remodel_attr,
        shoe_bind_level=equipment.shoe_bind_level,
        shoe_four_symbol=equipment.shoe_four_symbol,
        mask_explosion_hole=equipment.mask_explosion_hole,
        accessory_strength=equipment.accessory_strength,
        accessory_explosion_hole=equipment.accessory_explosion_hole,
        accessory_speed=equipment.accessory_speed,
        accessory_jump=equipment.accessory_jump,
        wing_explosion_hole=equipment.wing_explosion_hole,
        talisman_explosion_hole=equipment.talisman_explosion_hole,
        talisman_note=equipment.talisman_note,
        enhance_level=equipment.enhance_level,
        open_holes=equipment.open_holes,
        hole_status=equipment.hole_status,
        prestige=equipment.prestige,
        old_prestige=equipment.old_prestige,
        inlay=equipment.inlay,
        creator=equipment.creator,
        life=equipment.life,
        skill_attr_name=equipment.skill_attr_name,
        skill_attr_level=equipment.skill_attr_level,
        riyue_skill_level=equipment.riyue_skill_level,
        base_hit=equipment.base_hit,
        intelligence=equipment.intelligence,
        yao_resist_level=equipment.yao_resist_level,
        stamina=equipment.stamina,
        agility=equipment.agility,
        blood_bonus=equipment.blood_bonus,
        xuanli_bonus=equipment.xuanli_bonus,
        remodel_hit=equipment.remodel_hit,
        ningshen_level=equipment.ningshen_level,
        raw_basic_attrs=equipment.raw_basic_attrs,
        raw_remodel_attrs=equipment.raw_remodel_attrs,
        raw_main_attr=equipment.raw_main_attr,
        price=equipment.price,
        record_date=record_date,
    )
    # SQLAlchemy 的典型写入三步：加入会话、提交事务、刷新数据库生成的字段。
    db.add(db_equipment)
    db.commit()
    db.refresh(db_equipment)
    return db_equipment


@router.get("/search", response_model=List[EquipmentResponse])
def search_equipment(
    name: Optional[str] = Query(None, description="装备名称（模糊查询）"),
    level: Optional[int] = Query(None, description="装备等级"),
    job: Optional[str] = Query(None, description="职业"),
    part: Optional[str] = Query(None, description="部位"),
    quality: Optional[str] = Query(None, description="品质"),
    remodel_type: Optional[str] = Query(None, description="改造"),
    attack: Optional[int] = Query(None, description="物攻"),
    strength: Optional[int] = Query(None, description="武力"),
    crit: Optional[int] = Query(None, description="必伤"),
    speed: Optional[int] = Query(None, description="奋迅"),
    magic_attack: Optional[int] = Query(None, description="魔攻"),
    damage_bonus: Optional[int] = Query(None, description="伤害强化"),
    remodel_attr: Optional[str] = Query(None, description="改造属性"),
    remodel_attr_level: Optional[int] = Query(None, description="改造属性等级"),
    four_damage: Optional[int] = Query(None, description="四象伤害"),
    top_magic_defense: Optional[int] = Query(None, description="上装魔防"),
    top_physical_defense: Optional[int] = Query(None, description="上装物防"),
    top_guard_resist_level: Optional[int] = Query(None, description="上装禁卫抗性等级"),
    top_physical_defense_bonus: Optional[int] = Query(None, description="上装物防强化"),
    top_magic_defense_bonus: Optional[int] = Query(None, description="上装魔防强化"),
    top_remodel_attr_level: Optional[int] = Query(None, description="上装禁卫改造属性等级"),
    top_four_symbol: Optional[int] = Query(None, description="上装四象"),
    helmet_physical_defense: Optional[int] = Query(None, description="头盔物防"),
    helmet_magic_defense: Optional[int] = Query(None, description="头盔魔防"),
    helmet_constitution: Optional[int] = Query(None, description="头盔体质"),
    helmet_physical_defense_bonus: Optional[int] = Query(None, description="头盔物防强化"),
    helmet_magic_defense_bonus: Optional[int] = Query(None, description="头盔魔防强化"),
    helmet_remodel_attr: Optional[str] = Query(None, description="头盔改造属性"),
    helmet_remodel_attr_level: Optional[int] = Query(None, description="头盔改造属性等级"),
    helmet_four_symbol: Optional[int] = Query(None, description="头盔四象"),
    glove_strength: Optional[int] = Query(None, description="手套武力"),
    glove_speed_resist_level: Optional[int] = Query(None, description="手套奋迅抗性等级"),
    glove_damage_bonus: Optional[int] = Query(None, description="手套伤害强化"),
    glove_crit_damage_level: Optional[int] = Query(None, description="手套必伤改造属性等级"),
    glove_four_symbol: Optional[int] = Query(None, description="手套四象"),
    bottom_physical_defense: Optional[int] = Query(None, description="下装物防"),
    bottom_magic_defense: Optional[int] = Query(None, description="下装魔防"),
    bottom_constitution: Optional[int] = Query(None, description="下装体质"),
    bottom_physical_defense_bonus: Optional[int] = Query(None, description="下装物防强化"),
    bottom_magic_defense_bonus: Optional[int] = Query(None, description="下装魔防强化"),
    bottom_fairy_spell_level: Optional[int] = Query(None, description="下装仙法改造属性等级"),
    bottom_four_symbol: Optional[int] = Query(None, description="下装四象"),
    shoe_speed: Optional[int] = Query(None, description="鞋子速度"),
    shoe_jump: Optional[int] = Query(None, description="鞋子跳跃"),
    shoe_evasion: Optional[int] = Query(None, description="鞋子回避"),
    shoe_remodel_attr: Optional[str] = Query(None, description="鞋子改造属性"),
    shoe_bind_level: Optional[int] = Query(None, description="鞋子改造属性等级"),
    shoe_four_symbol: Optional[int] = Query(None, description="鞋子四象"),
    mask_explosion_hole: Optional[int] = Query(None, description="面具爆孔"),
    accessory_strength: Optional[int] = Query(None, description="首饰武力"),
    accessory_explosion_hole: Optional[int] = Query(None, description="首饰爆孔"),
    accessory_speed: Optional[int] = Query(None, description="首饰速度"),
    accessory_jump: Optional[int] = Query(None, description="首饰跳跃"),
    wing_explosion_hole: Optional[int] = Query(None, description="翅膀爆孔"),
    talisman_explosion_hole: Optional[int] = Query(None, description="符咒爆孔"),
    talisman_note: Optional[int] = Query(None, description="符咒注"),
    enhance_level: Optional[int] = Query(None, description="强化等级"),
    open_holes: Optional[int] = Query(None, description="开孔数量"),
    hole_status: Optional[str] = Query(None, description="孔状态"),
    prestige: Optional[int] = Query(None, description="声望"),
    old_prestige: Optional[int] = Query(None, description="旧声望"),
    inlay: Optional[str] = Query(None, description="镶嵌（模糊查询）"),
    creator: Optional[str] = Query(None, description="铸造者"),
    life: Optional[int] = Query(None, description="生命"),
    skill_attr_name: Optional[str] = Query(None, description="技能属性名"),
    skill_attr_level: Optional[int] = Query(None, description="技能属性等级"),
    riyue_skill_level: Optional[int] = Query(None, description="日月如箭技能等级"),
    base_hit: Optional[int] = Query(None, description="基础命中"),
    intelligence: Optional[int] = Query(None, description="智力"),
    yao_resist_level: Optional[int] = Query(None, description="妖法抗性等级"),
    stamina: Optional[int] = Query(None, description="体力"),
    agility: Optional[int] = Query(None, description="灵活"),
    blood_bonus: Optional[int] = Query(None, description="血气增加"),
    xuanli_bonus: Optional[int] = Query(None, description="玄力增加"),
    remodel_hit: Optional[int] = Query(None, description="改造命中"),
    ningshen_level: Optional[int] = Query(None, description="宁神"),
    db: Session = Depends(get_db),
):
    """按用户填写的条件逐步拼接 SQL，最后按价格从低到高返回。"""
    query = db.query(Equipment)
    if name:
        query = query.filter(Equipment.name.contains(name))
    if level is not None:
        query = query.filter(Equipment.level == level)
    if job:
        query = query.filter(Equipment.job == job)
    if part:
        query = query.filter(Equipment.part == part)
    if quality:
        query = query.filter(Equipment.quality == quality)
    if remodel_type:
        query = query.filter(Equipment.remodel_type == remodel_type)
    if attack is not None:
        query = query.filter(Equipment.attack_min <= attack, Equipment.attack_max >= attack)
    if strength is not None:
        query = query.filter(Equipment.strength_min <= strength, Equipment.strength_max >= strength)
    if crit is not None:
        query = query.filter(Equipment.crit_min <= crit, Equipment.crit_max >= crit)
    if speed is not None:
        query = query.filter(Equipment.speed_min <= speed, Equipment.speed_max >= speed)
    if magic_attack is not None:
        query = query.filter(Equipment.magic_attack_min <= magic_attack, Equipment.magic_attack_max >= magic_attack)
    if damage_bonus is not None:
        query = query.filter(Equipment.damage_bonus == damage_bonus)
    if remodel_attr:
        query = query.filter(Equipment.remodel_attr == remodel_attr)
    if remodel_attr_level is not None:
        query = query.filter(Equipment.remodel_attr_level == remodel_attr_level)
    if four_damage is not None:
        query = query.filter(Equipment.four_damage == four_damage)
    if top_magic_defense is not None:
        query = query.filter(Equipment.top_magic_defense == top_magic_defense)
    if top_physical_defense is not None:
        query = query.filter(Equipment.top_physical_defense == top_physical_defense)
    if top_guard_resist_level is not None:
        query = query.filter(Equipment.top_guard_resist_level == top_guard_resist_level)
    if top_physical_defense_bonus is not None:
        query = query.filter(Equipment.top_physical_defense_bonus == top_physical_defense_bonus)
    if top_magic_defense_bonus is not None:
        query = query.filter(Equipment.top_magic_defense_bonus == top_magic_defense_bonus)
    if top_remodel_attr_level is not None:
        query = query.filter(Equipment.top_remodel_attr_level == top_remodel_attr_level)
    if top_four_symbol is not None:
        query = query.filter(Equipment.top_four_symbol == top_four_symbol)
    if helmet_physical_defense is not None:
        query = query.filter(Equipment.helmet_physical_defense == helmet_physical_defense)
    if helmet_magic_defense is not None:
        query = query.filter(Equipment.helmet_magic_defense == helmet_magic_defense)
    if helmet_constitution is not None:
        query = query.filter(Equipment.helmet_constitution == helmet_constitution)
    if helmet_physical_defense_bonus is not None:
        query = query.filter(Equipment.helmet_physical_defense_bonus == helmet_physical_defense_bonus)
    if helmet_magic_defense_bonus is not None:
        query = query.filter(Equipment.helmet_magic_defense_bonus == helmet_magic_defense_bonus)
    if helmet_remodel_attr:
        query = query.filter(Equipment.helmet_remodel_attr == helmet_remodel_attr)
    if helmet_remodel_attr_level is not None:
        query = query.filter(Equipment.helmet_remodel_attr_level == helmet_remodel_attr_level)
    if helmet_four_symbol is not None:
        query = query.filter(Equipment.helmet_four_symbol == helmet_four_symbol)
    if glove_strength is not None:
        query = query.filter(Equipment.glove_strength == glove_strength)
    if glove_speed_resist_level is not None:
        query = query.filter(Equipment.glove_speed_resist_level == glove_speed_resist_level)
    if glove_damage_bonus is not None:
        query = query.filter(Equipment.glove_damage_bonus == glove_damage_bonus)
    if glove_crit_damage_level is not None:
        query = query.filter(Equipment.glove_crit_damage_level == glove_crit_damage_level)
    if glove_four_symbol is not None:
        query = query.filter(Equipment.glove_four_symbol == glove_four_symbol)
    if bottom_physical_defense is not None:
        query = query.filter(Equipment.bottom_physical_defense == bottom_physical_defense)
    if bottom_magic_defense is not None:
        query = query.filter(Equipment.bottom_magic_defense == bottom_magic_defense)
    if bottom_constitution is not None:
        query = query.filter(Equipment.bottom_constitution == bottom_constitution)
    if bottom_physical_defense_bonus is not None:
        query = query.filter(Equipment.bottom_physical_defense_bonus == bottom_physical_defense_bonus)
    if bottom_magic_defense_bonus is not None:
        query = query.filter(Equipment.bottom_magic_defense_bonus == bottom_magic_defense_bonus)
    if bottom_fairy_spell_level is not None:
        query = query.filter(Equipment.bottom_fairy_spell_level == bottom_fairy_spell_level)
    if bottom_four_symbol is not None:
        query = query.filter(Equipment.bottom_four_symbol == bottom_four_symbol)
    if shoe_speed is not None:
        query = query.filter(Equipment.shoe_speed == shoe_speed)
    if shoe_jump is not None:
        query = query.filter(Equipment.shoe_jump == shoe_jump)
    if shoe_evasion is not None:
        query = query.filter(Equipment.shoe_evasion == shoe_evasion)
    if shoe_remodel_attr:
        query = query.filter(Equipment.shoe_remodel_attr == shoe_remodel_attr)
    if shoe_bind_level is not None:
        query = query.filter(Equipment.shoe_bind_level == shoe_bind_level)
    if shoe_four_symbol is not None:
        query = query.filter(Equipment.shoe_four_symbol == shoe_four_symbol)
    if mask_explosion_hole is not None:
        query = query.filter(Equipment.mask_explosion_hole == mask_explosion_hole)
    if accessory_strength is not None:
        query = query.filter(Equipment.accessory_strength == accessory_strength)
    if accessory_explosion_hole is not None:
        query = query.filter(Equipment.accessory_explosion_hole == accessory_explosion_hole)
    if accessory_speed is not None:
        query = query.filter(Equipment.accessory_speed == accessory_speed)
    if accessory_jump is not None:
        query = query.filter(Equipment.accessory_jump == accessory_jump)
    if wing_explosion_hole is not None:
        query = query.filter(Equipment.wing_explosion_hole == wing_explosion_hole)
    if talisman_explosion_hole is not None:
        query = query.filter(Equipment.talisman_explosion_hole == talisman_explosion_hole)
    if talisman_note is not None:
        query = query.filter(Equipment.talisman_note == talisman_note)
    if enhance_level is not None:
        query = query.filter(Equipment.enhance_level == enhance_level)
    if open_holes is not None:
        query = query.filter(Equipment.open_holes == open_holes)
    if hole_status:
        query = query.filter(Equipment.hole_status == hole_status)
    if prestige is not None:
        query = query.filter(Equipment.prestige == prestige)
    if old_prestige is not None:
        query = query.filter(Equipment.old_prestige == old_prestige)
    if inlay:
        query = query.filter(Equipment.inlay.contains(inlay))
    if creator:
        query = query.filter(Equipment.creator == creator)
    if life is not None:
        query = query.filter(Equipment.life == life)
    if skill_attr_name:
        query = query.filter(Equipment.skill_attr_name.contains(skill_attr_name))
    if skill_attr_level is not None:
        query = query.filter(Equipment.skill_attr_level == skill_attr_level)
    if riyue_skill_level is not None:
        query = query.filter(Equipment.riyue_skill_level == riyue_skill_level)
    if base_hit is not None:
        query = query.filter(Equipment.base_hit == base_hit)
    if intelligence is not None:
        query = query.filter(Equipment.intelligence == intelligence)
    if yao_resist_level is not None:
        query = query.filter(Equipment.yao_resist_level == yao_resist_level)
    if stamina is not None:
        query = query.filter(Equipment.stamina == stamina)
    if agility is not None:
        query = query.filter(Equipment.agility == agility)
    if blood_bonus is not None:
        query = query.filter(Equipment.blood_bonus == blood_bonus)
    if xuanli_bonus is not None:
        query = query.filter(Equipment.xuanli_bonus == xuanli_bonus)
    if remodel_hit is not None:
        query = query.filter(Equipment.remodel_hit == remodel_hit)
    if ningshen_level is not None:
        query = query.filter(Equipment.ningshen_level == ningshen_level)
    return query.order_by(Equipment.price.asc()).all()


@router.delete("/{equipment_id}")
def delete_equipment(equipment_id: int, db: Session = Depends(get_db)):
    """根据主键删除一条装备记录；不存在时返回 HTTP 404。"""
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="装备不存在")
    db.delete(equipment)
    db.commit()
    return {"message": "删除成功", "id": equipment_id}
