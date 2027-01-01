from sqlalchemy import Column, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func

from app.database import Base


class Partner(Base):
    """子女养成成本快照表。

    历史命名仍然叫 Partner，前端展示名称已经改为“子女”。
    """
    __tablename__ = "partners"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, nullable=False)
    level_cost = Column(Float, nullable=False, default=0)
    marrow_cost = Column(Float, nullable=False, default=0)
    active_skill_cost = Column(Float, nullable=False, default=0)
    passive_open_cost = Column(Float, nullable=False, default=0)
    passive_class_cost = Column(Float, nullable=False, default=0)
    passive_skill_cost = Column(Float, nullable=False, default=0)
    total_cost = Column(Float, nullable=False, default=0)
    discount = Column(Float, nullable=True)
    discounted_total_cost = Column(Float, nullable=True)
    level_detail = Column(Text, nullable=True)
    marrow_detail = Column(Text, nullable=True)
    active_skill_detail = Column(Text, nullable=True)
    passive_skill_detail = Column(Text, nullable=True)
    note = Column(Text, nullable=True)
    record_date = Column(Date, nullable=False, server_default=func.current_date())
    created_at = Column(DateTime, server_default=func.now())
