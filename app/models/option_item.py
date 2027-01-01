from sqlalchemy import Column, DateTime, Integer, String, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base


class OptionItem(Base):
    """用户自定义下拉选项表。"""
    __tablename__ = "option_items"
    __table_args__ = (
        # 同一模块、同一字段下，不允许出现两个完全相同的下拉选项。
        UniqueConstraint("module", "field", "value", name="uq_option_item_module_field_value"),
    )

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    module = Column(String, index=True, nullable=False)
    field = Column(String, index=True, nullable=False)
    value = Column(String, nullable=False)
    meta = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
