from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.purchase import Purchase
from app.schemas.purchase import PurchaseCreate, PurchaseResponse

router = APIRouter(prefix="/purchases", tags=["purchases"])


@router.post("/", response_model=PurchaseResponse)
def create_purchase(purchase: PurchaseCreate, db: Session = Depends(get_db)):
    """保存一条实际购买快照，便于回看成交价格。"""
    if purchase.price > 10000000000:
        raise HTTPException(status_code=400, detail="价格不能超过100亿")
    if purchase.quantity < 1:
        raise HTTPException(status_code=400, detail="数量至少为1")

    db_purchase = Purchase(
        source_module=purchase.source_module,
        source_record_id=purchase.source_record_id,
        item_name=purchase.item_name,
        item_summary=purchase.item_summary,
        price=purchase.price,
        quantity=purchase.quantity,
        purchase_date=purchase.purchase_date or date.today(),
        seller=purchase.seller,
        note=purchase.note,
    )
    db.add(db_purchase)
    db.commit()
    db.refresh(db_purchase)
    return db_purchase


@router.get("/search", response_model=List[PurchaseResponse])
def search_purchases(
    source_module: Optional[str] = Query(None, description="来源系统"),
    item_name: Optional[str] = Query(None, description="名称（模糊查询）"),
    keyword: Optional[str] = Query(None, description="摘要/备注关键词"),
    purchase_date: Optional[date] = Query(None, description="购买日期"),
    db: Session = Depends(get_db),
):
    """筛选购买历史，默认让最近购买的记录排在前面。"""
    query = db.query(Purchase)
    if source_module:
        query = query.filter(Purchase.source_module == source_module)
    if item_name:
        query = query.filter(Purchase.item_name.contains(item_name))
    if keyword:
        query = query.filter(
            Purchase.item_summary.contains(keyword) | Purchase.note.contains(keyword)
        )
    if purchase_date:
        query = query.filter(Purchase.purchase_date == purchase_date)
    return query.order_by(Purchase.purchase_date.desc(), Purchase.id.desc()).all()


@router.delete("/by-date/{purchase_date}")
def delete_purchases_by_date(purchase_date: date, db: Session = Depends(get_db)):
    """删除某一天的全部购买记录。"""
    purchases = db.query(Purchase).filter(Purchase.purchase_date == purchase_date).all()
    if not purchases:
        raise HTTPException(status_code=404, detail="这一天没有购买记录")
    deleted_ids = [purchase.id for purchase in purchases]
    for purchase in purchases:
        db.delete(purchase)
    db.commit()
    return {
        "message": "删除成功",
        "purchase_date": purchase_date,
        "deleted_count": len(deleted_ids),
        "deleted_ids": deleted_ids,
    }


@router.delete("/{purchase_id}")
def delete_purchase(purchase_id: int, db: Session = Depends(get_db)):
    """删除指定购买记录。"""
    purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="购买记录不存在")
    db.delete(purchase)
    db.commit()
    return {"message": "删除成功", "id": purchase_id}
