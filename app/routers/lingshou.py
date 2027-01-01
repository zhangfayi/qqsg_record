from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lingshou import Lingshou
from app.schemas.lingshou import LingshouCreate, LingshouResponse

router = APIRouter(prefix="/lingshou", tags=["lingshou"])


@router.post("/", response_model=LingshouResponse)
def create_lingshou(lingshou: LingshouCreate, db: Session = Depends(get_db)):
    """新增灵兽记录，最多保存四组技能和对应等级。"""
    if lingshou.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    db_lingshou = Lingshou(
        type=lingshou.type,
        grade=lingshou.grade,
        name=lingshou.name,
        level=lingshou.level,
        experience=lingshou.experience,
        max_level=lingshou.max_level,
        mutation_effect=lingshou.mutation_effect or "",
        mutation_color=lingshou.mutation_color or "",
        mutation_color_code=lingshou.mutation_color_code,
        name_color_code=lingshou.name_color_code,
        raw_attrs=lingshou.raw_attrs,
        skill_1=lingshou.skill_1,
        skill_level_1=lingshou.skill_level_1,
        skill_2=lingshou.skill_2,
        skill_level_2=lingshou.skill_level_2,
        skill_3=lingshou.skill_3,
        skill_level_3=lingshou.skill_level_3,
        skill_4=lingshou.skill_4,
        skill_level_4=lingshou.skill_level_4,
        price=lingshou.price,
        record_date=lingshou.record_date or date.today(),
    )
    db.add(db_lingshou)
    db.commit()
    db.refresh(db_lingshou)
    return db_lingshou


@router.get("/search", response_model=List[LingshouResponse])
def search_lingshou(
    type: Optional[str] = Query(None, description="类型"),
    grade: Optional[str] = Query(None, description="品级"),
    name: Optional[str] = Query(None, description="灵兽名称（模糊查询）"),
    level: Optional[int] = Query(None, description="灵兽等级"),
    mutation_effect: Optional[str] = Query(None, description="变异效果"),
    mutation_color: Optional[str] = Query(None, description="变异颜色"),
    skill: Optional[List[str]] = Query(None, description="技能，可传多个；顺序无关"),
    skill_level: Optional[List[int]] = Query(None, description="技能等级，可与 skill 按顺序配对"),
    skill_1: Optional[str] = Query(None, description="查询技能1"),
    skill_level_1: Optional[int] = Query(None, description="查询技能1等级"),
    skill_2: Optional[str] = Query(None, description="查询技能2"),
    skill_level_2: Optional[int] = Query(None, description="查询技能2等级"),
    skill_3: Optional[str] = Query(None, description="查询技能3"),
    skill_level_3: Optional[int] = Query(None, description="查询技能3等级"),
    skill_4: Optional[str] = Query(None, description="查询技能4"),
    skill_level_4: Optional[int] = Query(None, description="查询技能4等级"),
    db: Session = Depends(get_db),
):
    """筛选灵兽；技能可以出现在四个槽位中的任意一个。"""
    query = db.query(Lingshou)
    if type:
        query = query.filter(Lingshou.type == type)
    if grade:
        query = query.filter(Lingshou.grade == grade)
    if name:
        query = query.filter(Lingshou.name.contains(name))
    if level is not None:
        query = query.filter(Lingshou.level == level)
    if mutation_effect:
        query = query.filter(Lingshou.mutation_effect == mutation_effect)
    if mutation_color:
        query = query.filter(Lingshou.mutation_color == mutation_color)
    skill_columns = [getattr(Lingshou, f"skill_{index}") for index in range(1, 5)]
    level_columns = [getattr(Lingshou, f"skill_level_{index}") for index in range(1, 5)]
    explicit_skill_filters = [
        (skill_1, skill_level_1),
        (skill_2, skill_level_2),
        (skill_3, skill_level_3),
        (skill_4, skill_level_4),
    ]
    # 查询“技能 A 3级”时，技能名称和等级必须出现在同一个槽位。
    for skill_name, level in explicit_skill_filters:
        if skill_name and level is not None:
            query = query.filter(or_(*[
                and_(skill_columns[column_index] == skill_name, level_columns[column_index] == level)
                for column_index in range(4)
            ]))
        elif skill_name:
            query = query.filter(or_(*[column == skill_name for column in skill_columns]))
        elif level is not None:
            query = query.filter(or_(*[column == level for column in level_columns]))
    if skill:
        levels = skill_level or []
        for index, skill_name in enumerate(skill):
            paired_level = levels[index] if index < len(levels) else None
            if paired_level is None:
                query = query.filter(or_(*[column == skill_name for column in skill_columns]))
            else:
                query = query.filter(or_(*[
                    and_(skill_columns[column_index] == skill_name, level_columns[column_index] == paired_level)
                    for column_index in range(4)
                ]))
    elif skill_level:
        level_columns = [getattr(Lingshou, f"skill_level_{index}") for index in range(1, 5)]
        for level in skill_level:
            query = query.filter(or_(*[column == level for column in level_columns]))
    return query.order_by(Lingshou.price.asc()).all()


@router.delete("/{lingshou_id}")
def delete_lingshou(lingshou_id: int, db: Session = Depends(get_db)):
    """删除指定灵兽记录。"""
    lingshou = db.query(Lingshou).filter(Lingshou.id == lingshou_id).first()
    if not lingshou:
        raise HTTPException(status_code=404, detail="灵兽不存在")
    db.delete(lingshou)
    db.commit()
    return {"message": "删除成功", "id": lingshou_id}
