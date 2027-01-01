from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.partner import Partner
from app.schemas.partner import PartnerCreate, PartnerResponse

router = APIRouter(prefix="/partners", tags=["partners"])

MAX_COST = 10000000000


def normalized_cost(value: Optional[float]) -> float:
    """把未填写的成本统一转换为 0，简化后续加法和入库。"""
    return float(value or 0)


def ensure_cost_cap(value: float):
    """统一限制单项成本，避免误输入一个异常大的数字。"""
    if value > MAX_COST:
        raise HTTPException(status_code=400, detail="成本不能超过100亿")


@router.post("/", response_model=PartnerResponse)
def create_partner(partner: PartnerCreate, db: Session = Depends(get_db)):
    """新增子女养成成本快照，并在需要时自动计算总成本。"""
    level_cost = normalized_cost(partner.level_cost)
    marrow_cost = normalized_cost(partner.marrow_cost)
    active_skill_cost = normalized_cost(partner.active_skill_cost)
    passive_open_cost = normalized_cost(partner.passive_open_cost)
    passive_class_cost = normalized_cost(partner.passive_class_cost)
    passive_skill_cost = normalized_cost(partner.passive_skill_cost)
    total_cost = normalized_cost(partner.total_cost)
    if partner.total_cost is None:
        total_cost = level_cost + marrow_cost + active_skill_cost + passive_skill_cost

    for cost in [level_cost, marrow_cost, active_skill_cost, passive_open_cost, passive_class_cost, passive_skill_cost, total_cost]:
        ensure_cost_cap(cost)
    if partner.discounted_total_cost is not None:
        ensure_cost_cap(partner.discounted_total_cost)

    db_partner = Partner(
        name=partner.name,
        level_cost=level_cost,
        marrow_cost=marrow_cost,
        active_skill_cost=active_skill_cost,
        passive_open_cost=passive_open_cost,
        passive_class_cost=passive_class_cost,
        passive_skill_cost=passive_skill_cost,
        total_cost=total_cost,
        discount=partner.discount,
        discounted_total_cost=partner.discounted_total_cost,
        level_detail=partner.level_detail,
        marrow_detail=partner.marrow_detail,
        active_skill_detail=partner.active_skill_detail,
        passive_skill_detail=partner.passive_skill_detail,
        note=partner.note,
        record_date=partner.record_date or date.today(),
    )
    db.add(db_partner)
    db.commit()
    db.refresh(db_partner)
    return db_partner


@router.get("/search", response_model=List[PartnerResponse])
def search_partners(
    name: Optional[str] = Query(None, description="子女名称（模糊查询）"),
    keyword: Optional[str] = Query(None, description="备注关键词（模糊查询）"),
    db: Session = Depends(get_db),
):
    """搜索子女成本记录，优先按照折后总价排序。"""
    query = db.query(Partner)
    if name:
        query = query.filter(Partner.name.contains(name))
    if keyword:
        query = query.filter(Partner.note.contains(keyword))
    return query.order_by(func.coalesce(Partner.discounted_total_cost, Partner.total_cost).asc()).all()


@router.delete("/{partner_id}")
def delete_partner(partner_id: int, db: Session = Depends(get_db)):
    """删除指定子女成本记录。"""
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="子女记录不存在")
    db.delete(partner)
    db.commit()
    return {"message": "删除成功", "id": partner_id}
