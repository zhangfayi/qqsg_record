from sqlalchemy import Column, Date, DateTime, Float, Integer, String
from sqlalchemy.sql import func
from app.database import Base


class Lingshou(Base):
    """灵兽价格记录表；每个技能槽位旁边保存对应等级。"""
    __tablename__ = "lingshou"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(String, index=True, nullable=False)
    grade = Column(String, nullable=False)
    name = Column(String, index=True, nullable=False)
    level = Column(Integer, nullable=True)
    experience = Column(Integer, nullable=True)
    max_level = Column(Integer, nullable=True)
    mutation_effect = Column(String, nullable=True)
    mutation_color = Column(String, nullable=True)
    mutation_color_code = Column(String, nullable=True)
    name_color_code = Column(String, nullable=True)
    raw_attrs = Column(String, nullable=True)
    skill_1 = Column(String, nullable=True)
    skill_level_1 = Column(Integer, nullable=True)
    skill_2 = Column(String, nullable=True)
    skill_level_2 = Column(Integer, nullable=True)
    skill_3 = Column(String, nullable=True)
    skill_level_3 = Column(Integer, nullable=True)
    skill_4 = Column(String, nullable=True)
    skill_level_4 = Column(Integer, nullable=True)
    price = Column(Float, nullable=False)
    record_date = Column(Date, nullable=False, server_default=func.current_date())
    created_at = Column(DateTime, server_default=func.now())
