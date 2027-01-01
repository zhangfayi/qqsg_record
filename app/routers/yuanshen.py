from fastapi import APIRouter, Depends, Query, HTTPException, File, UploadFile, Request
from sqlalchemy import or_
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.models.yuanshen import Yuanshen
from app.schemas.yuanshen import YuanshenCreate, YuanshenResponse
from app.services.equipment_ocr import run_ocr
from app.services.yuanshen_ocr import parse_yuanshen_icon_matches, parse_yuanshen_ocr

router = APIRouter(prefix="/yuanshen", tags=["yuanshen"])

YUANSHEN_EXTRA_FIELD_TYPES = {
    "level": int,
    "tier": int,
    "rating": str,
    "luck": int,
    "four_symbol": str,
    "remaining_points": int,
    "essence": int,
    "total_fusion": int,
    "physical_attack_growth_value": float,
    "magic_attack_growth_value": float,
    "physical_defense_growth_value": float,
    "magic_defense_growth_value": float,
    "attack_match_growth_value": float,
    "defense_match_growth_value": float,
    "physical_attack_percent": float,
    "magic_attack_percent": float,
    "physical_defense_percent": float,
    "magic_defense_percent": float,
    "attack_match_percent": float,
    "defense_match_percent": float,
    "physical_attack_base_points": float,
    "magic_attack_base_points": float,
    "physical_defense_base_points": float,
    "magic_defense_base_points": float,
    "attack_match_base_points": float,
    "defense_match_base_points": float,
    "physical_attack_extra_points": float,
    "magic_attack_extra_points": float,
    "physical_defense_extra_points": float,
    "magic_defense_extra_points": float,
    "attack_match_extra_points": float,
    "defense_match_extra_points": float,
    "physical_attack_pill": float,
    "magic_attack_pill": float,
    "physical_defense_pill": float,
    "magic_defense_pill": float,
    "physical_attack_rating": str,
    "magic_attack_rating": str,
    "physical_defense_rating": str,
    "magic_defense_rating": str,
    "attack_match_rating": str,
    "defense_match_rating": str,
}


@router.post("/ocr")
async def recognize_yuanshen_image(
    image: UploadFile = File(...),
    icon_engine: str = Query("template", description="图标识别引擎：cnn/template；cnn 仅用于技能，特技仍使用模板"),
):
    """识别元神截图：普通文字交给 OCR，技能图标交给模板或 CNN 匹配。"""
    if image.content_type and not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="图片不能为空")
    if len(image_bytes) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="图片不能超过8MB")

    try:
        ocr_result = run_ocr(image_bytes)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    parsed = parse_yuanshen_ocr(ocr_result["raw_text"])
    try:
        icon_matches = parse_yuanshen_icon_matches(image_bytes, icon_engine=icon_engine)
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    parsed["warnings"].extend(icon_matches["warnings"])
    fields = parsed["fields"]
    for index, match in enumerate(icon_matches["skills"], start=1):
        fields[f"skill_{index}"] = match["name"]
        fields[f"skill_{index}_score"] = match["score"]
    for index, match in enumerate(icon_matches["specials"], start=1):
        fields[f"special_{index}"] = match["name"]
        fields[f"special_{index}_score"] = match["score"]
    return {
        "raw_text": ocr_result["raw_text"],
        "lines": ocr_result["lines"],
        "confidence": ocr_result["confidence"],
        "fields": fields,
        "warnings": parsed["warnings"],
        "icon_engine": icon_matches.get("engine", "template"),
    }


@router.post("/", response_model=YuanshenResponse)
def create_yuanshen(yuanshen: YuanshenCreate, db: Session = Depends(get_db)):
    """新增元神记录，并把非空技能、特技紧凑地存入固定槽位。"""
    if yuanshen.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    skills = [
        yuanshen.skill_1,
        yuanshen.skill_2,
        yuanshen.skill_3,
        yuanshen.skill_4,
        yuanshen.skill_5,
    ]
    skills = [skill for skill in skills if skill]
    if len(skills) == 0:
        raise HTTPException(status_code=400, detail="元神至少需要选择1个技能")
    if len(skills) > 5:
        raise HTTPException(status_code=400, detail="元神最多选择5个技能")
    specials = [
        yuanshen.special_1,
        yuanshen.special_2,
        yuanshen.special_3,
    ]
    specials = [special for special in specials if special]
    if len(specials) > 3:
        raise HTTPException(status_code=400, detail="元神最多选择3个特技")
    record_date = yuanshen.record_date or date.today()
    db_yuanshen = Yuanshen(
        name=yuanshen.name,
        physical_attack_growth=yuanshen.physical_attack_growth,
        magic_attack_growth=yuanshen.magic_attack_growth,
        physical_defense_growth=yuanshen.physical_defense_growth,
        magic_defense_growth=yuanshen.magic_defense_growth,
        attack_match_growth=yuanshen.attack_match_growth,
        defense_match_growth=yuanshen.defense_match_growth,
        skill_1=skills[0] if len(skills) > 0 else None,
        skill_2=skills[1] if len(skills) > 1 else None,
        skill_3=skills[2] if len(skills) > 2 else None,
        skill_4=skills[3] if len(skills) > 3 else None,
        skill_5=skills[4] if len(skills) > 4 else None,
        special_1=specials[0] if len(specials) > 0 else None,
        special_2=specials[1] if len(specials) > 1 else None,
        special_3=specials[2] if len(specials) > 2 else None,
        fusion=yuanshen.fusion,
        **{field: getattr(yuanshen, field) for field in YUANSHEN_EXTRA_FIELD_TYPES},
        price=yuanshen.price,
        record_date=record_date,
    )
    db.add(db_yuanshen)
    db.commit()
    db.refresh(db_yuanshen)
    return db_yuanshen


@router.get("/search", response_model=List[YuanshenResponse])
def search_yuanshen(
    request: Request,
    name: Optional[str] = Query(None, description="元神名称（模糊查询）"),
    physical_attack_growth: Optional[str] = Query(None, description="物攻成长"),
    magic_attack_growth: Optional[str] = Query(None, description="法攻成长"),
    physical_defense_growth: Optional[str] = Query(None, description="物防成长"),
    magic_defense_growth: Optional[str] = Query(None, description="法防成长"),
    attack_match_growth: Optional[str] = Query(None, description="攻配成长"),
    defense_match_growth: Optional[str] = Query(None, description="防配成长"),
    skill: Optional[List[str]] = Query(None, description="技能，可传多个；顺序无关"),
    special: Optional[List[str]] = Query(None, description="特技，可传多个；顺序无关"),
    fusion: Optional[int] = Query(None, description="融合"),
    db: Session = Depends(get_db),
):
    """组合元神筛选条件；多个技能条件之间是“同时满足”的关系。"""
    query = db.query(Yuanshen)
    if name:
        query = query.filter(Yuanshen.name.contains(name))
    if physical_attack_growth:
        query = query.filter(Yuanshen.physical_attack_growth == physical_attack_growth)
    if magic_attack_growth:
        query = query.filter(Yuanshen.magic_attack_growth == magic_attack_growth)
    if physical_defense_growth:
        query = query.filter(Yuanshen.physical_defense_growth == physical_defense_growth)
    if magic_defense_growth:
        query = query.filter(Yuanshen.magic_defense_growth == magic_defense_growth)
    if attack_match_growth:
        query = query.filter(Yuanshen.attack_match_growth == attack_match_growth)
    if defense_match_growth:
        query = query.filter(Yuanshen.defense_match_growth == defense_match_growth)
    if skill:
        for skill_name in skill:
            query = query.filter(
                or_(
                    Yuanshen.skill_1 == skill_name,
                    Yuanshen.skill_2 == skill_name,
                    Yuanshen.skill_3 == skill_name,
                    Yuanshen.skill_4 == skill_name,
                    Yuanshen.skill_5 == skill_name,
                )
            )
    if special:
        for special_name in special:
            query = query.filter(
                or_(
                    Yuanshen.special_1 == special_name,
                    Yuanshen.special_2 == special_name,
                    Yuanshen.special_3 == special_name,
                )
            )
    if fusion is not None:
        query = query.filter(Yuanshen.fusion == fusion)
    for field, parser in YUANSHEN_EXTRA_FIELD_TYPES.items():
        raw_value = request.query_params.get(field)
        if raw_value in (None, ""):
            continue
        try:
            value = parser(raw_value)
        except ValueError:
            continue
        column = getattr(Yuanshen, field)
        if parser is str:
            query = query.filter(column == value)
        else:
            query = query.filter(column == value)
    return query.order_by(Yuanshen.price.asc()).all()


@router.delete("/{yuanshen_id}")
def delete_yuanshen(yuanshen_id: int, db: Session = Depends(get_db)):
    """删除指定元神记录。"""
    yuanshen = db.query(Yuanshen).filter(Yuanshen.id == yuanshen_id).first()
    if not yuanshen:
        raise HTTPException(status_code=404, detail="元神不存在")
    db.delete(yuanshen)
    db.commit()
    return {"message": "删除成功", "id": yuanshen_id}
