from sqlalchemy import Column, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.sql import func
from app.database import Base


class Lingzhu(Base):
    """灵珠价格记录表。"""
    __tablename__ = "lingzhu"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, nullable=False)
    color = Column(String, index=True, nullable=True)
    type = Column(String, index=True, nullable=True)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    record_date = Column(Date, nullable=False, server_default=func.current_date())
    created_at = Column(DateTime, server_default=func.now())
