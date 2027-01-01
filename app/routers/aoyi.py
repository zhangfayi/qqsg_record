from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.aoyi import Aoyi
from app.schemas.aoyi import AoyiCreate, AoyiResponse
from app.services.aoyi_ocr import parse_aoyi_icon_matches, parse_aoyi_ocr
from app.services.equipment_ocr import run_ocr

router = APIRouter(prefix="/aoyi", tags=["aoyi"])


def get_aoyi_skills(aoyi: AoyiCreate):
    """收集非空技能，避免数据库中间出现空槽位。"""
    skills = [
        aoyi.skill_1,
        aoyi.skill_2,
        aoyi.skill_3,
        aoyi.skill_4,
        aoyi.skill_5,
        aoyi.skill_6,
        aoyi.skill_7,
        aoyi.skill_8,
        aoyi.skill_9,
        aoyi.skill_10,
        aoyi.skill_11,
        aoyi.skill_12,
        aoyi.skill_13,
        aoyi.skill_14,
        aoyi.skill_15,
    ]
    return [skill for skill in skills if skill]


@router.post("/ocr")
async def recognize_aoyi_image(
    image: UploadFile = File(...),
    recognize_skills: bool = Query(False, description="是否识别奥义技能；默认只识别文本属性"),
):
    """识别奥义截图；技能图标识别较耗时，所以由查询参数决定是否开启。"""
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
    parsed = parse_aoyi_ocr(ocr_result["raw_text"])
    if recognize_skills:
        try:
            icon_matches = parse_aoyi_icon_matches(image_bytes)
        except RuntimeError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        parsed["warnings"].extend(icon_matches["warnings"])
        for index, match in enumerate(icon_matches["skills"], start=1):
            parsed["fields"][f"skill_{index}"] = match["name"]
            parsed["fields"][f"skill_{index}_score"] = match["score"]
            parsed["fields"][f"skill_{index}_row"] = match["row"]
    else:
        parsed["warnings"].append("奥义技能识别未开启")
    return {
        "raw_text": ocr_result["raw_text"],
        "lines": ocr_result["lines"],
        "confidence": ocr_result["confidence"],
        "fields": parsed["fields"],
        "warnings": parsed["warnings"],
    }


@router.post("/", response_model=AoyiResponse)
def create_aoyi(aoyi: AoyiCreate, db: Session = Depends(get_db)):
    """校验奥义数值范围后新增记录。"""
    if aoyi.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    if not (0 <= aoyi.talent_points <= 69):
        raise HTTPException(status_code=400, detail="奥义天赋点范围是0-69")
    for value in [aoyi.physical_damage, aoyi.magic_damage, aoyi.physical_defense, aoyi.magic_defense]:
        if value is not None and not (0 <= value <= 40):
            raise HTTPException(status_code=400, detail="奥义属性范围是0%-40%")
    skills = get_aoyi_skills(aoyi)
    if len(skills) == 0:
        raise HTTPException(status_code=400, detail="奥义至少需要选择1个技能")
    if len(skills) > 15:
        raise HTTPException(status_code=400, detail="奥义最多选择15个技能")

    db_aoyi = Aoyi(
        name=aoyi.name,
        level=aoyi.level,
        color=aoyi.color,
        experience=aoyi.experience,
        talent_value=aoyi.talent_value,
        talent_points=aoyi.talent_points,
        physical_damage_aptitude=aoyi.physical_damage_aptitude,
        physical_damage=aoyi.physical_damage,
        magic_damage_aptitude=aoyi.magic_damage_aptitude,
        magic_damage=aoyi.magic_damage,
        physical_defense_aptitude=aoyi.physical_defense_aptitude,
        physical_defense=aoyi.physical_defense,
        magic_defense_aptitude=aoyi.magic_defense_aptitude,
        magic_defense=aoyi.magic_defense,
        price=aoyi.price,
        record_date=aoyi.record_date or date.today(),
    )
    for index, skill in enumerate(skills, start=1):
        setattr(db_aoyi, f"skill_{index}", skill)
    db.add(db_aoyi)
    db.commit()
    db.refresh(db_aoyi)
    return db_aoyi


@router.get("/search", response_model=List[AoyiResponse])
def search_aoyi(
    name: Optional[str] = Query(None, description="奥义名称（模糊查询）"),
    talent_points: Optional[int] = Query(None, description="奥义天赋点"),
    physical_damage: Optional[float] = Query(None, description="最低物伤百分比"),
    magic_damage: Optional[float] = Query(None, description="最低法伤百分比"),
    physical_defense: Optional[float] = Query(None, description="最低物防百分比"),
    magic_defense: Optional[float] = Query(None, description="最低法防百分比"),
    skill: Optional[List[str]] = Query(None, description="技能，可传多个；顺序无关"),
    db: Session = Depends(get_db),
):
    """按名称、属性和技能组合筛选奥义，并按价格升序排列。"""
    query = db.query(Aoyi)
    if name:
        query = query.filter(Aoyi.name.contains(name))
    if talent_points is not None:
        query = query.filter(Aoyi.talent_points == talent_points)
    if physical_damage is not None:
        query = query.filter(Aoyi.physical_damage >= physical_damage)
    if magic_damage is not None:
        query = query.filter(Aoyi.magic_damage >= magic_damage)
    if physical_defense is not None:
        query = query.filter(Aoyi.physical_defense >= physical_defense)
    if magic_defense is not None:
        query = query.filter(Aoyi.magic_defense >= magic_defense)
    if skill:
        skill_columns = [getattr(Aoyi, f"skill_{index}") for index in range(1, 16)]
        for skill_name in skill:
            query = query.filter(or_(*[column == skill_name for column in skill_columns]))
    return query.order_by(Aoyi.price.asc()).all()


@router.delete("/{aoyi_id}")
def delete_aoyi(aoyi_id: int, db: Session = Depends(get_db)):
    """删除指定奥义记录。"""
    aoyi = db.query(Aoyi).filter(Aoyi.id == aoyi_id).first()
    if not aoyi:
        raise HTTPException(status_code=404, detail="奥义不存在")
    db.delete(aoyi)
    db.commit()
    return {"message": "删除成功", "id": aoyi_id}
