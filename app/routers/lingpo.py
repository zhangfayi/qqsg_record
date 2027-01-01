from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lingpo import Lingpo
from app.schemas.lingpo import LingpoCreate, LingpoResponse

router = APIRouter(prefix="/lingpo", tags=["lingpo"])


def parse_opened_query(value: Optional[str]) -> Optional[int]:
    """兼容旧前端选项：开灵查询只按 0/1 过滤。"""
    if value in (None, ""):
        return None
    text = str(value).strip()
    if text in {"1", "是", "true", "True"}:
        return 1
    if text in {"0", "否", "false", "False"}:
        return 0
    raise HTTPException(status_code=400, detail="开灵只能选择 是/否")


@router.post("/", response_model=LingpoResponse)
def create_lingpo(lingpo: LingpoCreate, db: Session = Depends(get_db)):
    """新增灵魄价格记录。"""
    if lingpo.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    db_lingpo = Lingpo(
        type=lingpo.type,
        name=lingpo.name,
        color=lingpo.color,
        level=lingpo.level,
        advanced=lingpo.advanced,
        opened=lingpo.opened,
        opened_attr=lingpo.opened_attr,
        experience=lingpo.experience,
        effect=lingpo.effect,
        price=lingpo.price,
        record_date=lingpo.record_date or date.today(),
    )
    db.add(db_lingpo)
    db.commit()
    db.refresh(db_lingpo)
    return db_lingpo


@router.get("/search", response_model=List[LingpoResponse])
def search_lingpo(
    type: Optional[str] = Query(None, description="类型"),
    name: Optional[str] = Query(None, description="名称（模糊查询）"),
    color: Optional[str] = Query(None, description="颜色等级"),
    level: Optional[int] = Query(None, description="等级"),
    advanced: Optional[int] = Query(None, description="进阶"),
    opened: Optional[str] = Query(None, description="开灵"),
    db: Session = Depends(get_db),
):
    """按已提供的条件筛选灵魄；未填写的条件不会进入 SQL。"""
    query = db.query(Lingpo)
    if type:
        query = query.filter(Lingpo.type == type)
    if name:
        query = query.filter(Lingpo.name.contains(name))
    if color:
        query = query.filter(Lingpo.color == color)
    if level is not None:
        query = query.filter(Lingpo.level == level)
    if advanced is not None:
        query = query.filter(Lingpo.advanced == advanced)
    opened_value = parse_opened_query(opened)
    if opened_value is not None:
        query = query.filter(Lingpo.opened == opened_value)
    return query.order_by(Lingpo.price.asc()).all()


@router.delete("/{lingpo_id}")
def delete_lingpo(lingpo_id: int, db: Session = Depends(get_db)):
    """删除指定灵魄记录。"""
    lingpo = db.query(Lingpo).filter(Lingpo.id == lingpo_id).first()
    if not lingpo:
        raise HTTPException(status_code=404, detail="灵魄不存在")
    db.delete(lingpo)
    db.commit()
    return {"message": "删除成功", "id": lingpo_id}
