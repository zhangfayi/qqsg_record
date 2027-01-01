from sqlalchemy import Column, Date, DateTime, Float, Integer, String
from sqlalchemy.sql import func
from app.database import Base


class Lingpo(Base):
    """灵魄价格记录表。"""
    __tablename__ = "lingpo"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(String, index=True, nullable=False)
    name = Column(String, index=True, nullable=False)
    color = Column(String, nullable=False)
    level = Column(Integer, nullable=False)
    advanced = Column(Integer, nullable=False)
    opened = Column(Integer, nullable=False)
    opened_attr = Column(String, nullable=True)
    experience = Column(Integer, nullable=True)
    effect = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    record_date = Column(Date, nullable=False, server_default=func.current_date())
    created_at = Column(DateTime, server_default=func.now())
