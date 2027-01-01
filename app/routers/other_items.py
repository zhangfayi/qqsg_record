from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.other_item import OtherItem
from app.schemas.other_item import OtherItemCreate, OtherItemResponse

router = APIRouter(prefix="/other-items", tags=["other-items"])


@router.post("/", response_model=OtherItemResponse)
def create_other_item(item: OtherItemCreate, db: Session = Depends(get_db)):
    """新增无法归入专用模块的普通物品记录。"""
    if item.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    db_item = OtherItem(
        name=item.name,
        description=item.description,
        price=item.price,
        record_date=item.record_date or date.today(),
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.get("/search", response_model=List[OtherItemResponse])
def search_other_items(
    name: Optional[str] = Query(None, description="物品名称（模糊查询）"),
    description: Optional[str] = Query(None, description="描述（模糊查询）"),
    db: Session = Depends(get_db),
):
    """按物品名称和描述进行模糊搜索。"""
    query = db.query(OtherItem)
    if name:
        query = query.filter(OtherItem.name.contains(name))
    if description:
        query = query.filter(OtherItem.description.contains(description))
    return query.order_by(OtherItem.price.asc()).all()


@router.delete("/{item_id}")
def delete_other_item(item_id: int, db: Session = Depends(get_db)):
    """删除指定普通物品记录。"""
    item = db.query(OtherItem).filter(OtherItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    db.delete(item)
    db.commit()
    return {"message": "删除成功", "id": item_id}
