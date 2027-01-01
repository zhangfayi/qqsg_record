from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.option_item import OptionItem
from app.schemas.options import OptionItemBulkCreate, OptionItemResponse

router = APIRouter(prefix="/options", tags=["options"])


@router.get("/", response_model=List[OptionItemResponse])
def list_options(
    module: Optional[str] = Query(None, description="模块：equipment 或 yuanshen"),
    field: Optional[str] = Query(None, description="字段名"),
    db: Session = Depends(get_db),
):
    """读取用户自定义下拉选项，可按所属模块筛选。"""
    query = db.query(OptionItem)
    if module:
        query = query.filter(OptionItem.module == module)
    if field:
        query = query.filter(OptionItem.field == field)
    return query.order_by(OptionItem.module.asc(), OptionItem.field.asc(), OptionItem.value.asc()).all()


@router.post("/", response_model=List[OptionItemResponse])
def save_options(payload: OptionItemBulkCreate, db: Session = Depends(get_db)):
    """批量保存下拉选项：已存在则更新 meta，不存在则新增。"""
    saved = []
    for item in payload.items:
        module = item.module.strip()
        field = item.field.strip()
        value = item.value.strip()
        if not module or not field or not value:
            continue

        # module + field + value 是联合唯一键，避免保存出重复选项。
        option = (
            db.query(OptionItem)
            .filter(
                OptionItem.module == module,
                OptionItem.field == field,
                OptionItem.value == value,
            )
            .first()
        )
        if option:
            option.meta = item.meta
        else:
            option = OptionItem(module=module, field=field, value=value, meta=item.meta)
            db.add(option)
        saved.append(option)

    db.commit()
    for option in saved:
        db.refresh(option)
    return saved


@router.delete("/{option_id}")
def delete_option(option_id: int, db: Session = Depends(get_db)):
    """删除指定自定义选项。"""
    option = db.query(OptionItem).filter(OptionItem.id == option_id).first()
    if not option:
        raise HTTPException(status_code=404, detail="选项不存在")
    db.delete(option)
    db.commit()
    return {"message": "删除成功", "id": option_id}
