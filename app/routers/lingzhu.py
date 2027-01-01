from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.lingzhu import Lingzhu
from app.schemas.lingzhu import LingzhuCreate, LingzhuResponse

router = APIRouter(prefix="/lingzhu", tags=["lingzhu"])


@router.post("/", response_model=LingzhuResponse)
def create_lingzhu(lingzhu: LingzhuCreate, db: Session = Depends(get_db)):
    """新增灵珠价格记录。"""
    if lingzhu.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    db_lingzhu = Lingzhu(
        name=lingzhu.name,
        color=lingzhu.color,
        type=lingzhu.type,
        description=lingzhu.description,
        price=lingzhu.price,
        record_date=lingzhu.record_date or date.today(),
    )
    db.add(db_lingzhu)
    db.commit()
    db.refresh(db_lingzhu)
    return db_lingzhu


@router.get("/search", response_model=List[LingzhuResponse])
def search_lingzhu(
    name: Optional[str] = Query(None, description="灵珠名称（模糊查询）"),
    color: Optional[str] = Query(None, description="颜色"),
    type: Optional[str] = Query(None, description="类型"),
    description: Optional[str] = Query(None, description="描述（模糊查询）"),
    db: Session = Depends(get_db),
):
    """按名称、颜色、类型和描述筛选灵珠。"""
    query = db.query(Lingzhu)
    if name:
        query = query.filter(Lingzhu.name.contains(name))
    if color:
        query = query.filter(Lingzhu.color == color)
    if type:
        query = query.filter(Lingzhu.type == type)
    if description:
        query = query.filter(Lingzhu.description.contains(description))
    return query.order_by(Lingzhu.price.asc()).all()


@router.delete("/{lingzhu_id}")
def delete_lingzhu(lingzhu_id: int, db: Session = Depends(get_db)):
    """删除指定灵珠价格记录。"""
    lingzhu = db.query(Lingzhu).filter(Lingzhu.id == lingzhu_id).first()
    if not lingzhu:
        raise HTTPException(status_code=404, detail="灵珠不存在")
    db.delete(lingzhu)
    db.commit()
    return {"message": "删除成功", "id": lingzhu_id}
