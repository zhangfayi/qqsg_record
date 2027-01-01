from sqlalchemy import Column, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func
from app.database import Base


class Purchase(Base):
    """实际购买快照表，可记录来源模块和原始记录 id。"""
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    source_module = Column(String, index=True, nullable=False)
    source_record_id = Column(Integer, nullable=True)
    item_name = Column(String, index=True, nullable=False)
    item_summary = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    purchase_date = Column(Date, nullable=False, server_default=func.current_date())
    seller = Column(String, nullable=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
