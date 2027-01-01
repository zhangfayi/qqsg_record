from sqlalchemy import Column, Date, DateTime, Float, Integer, String
from sqlalchemy.sql import func
from app.database import Base


class Aoyi(Base):
    """奥义价格记录表；一个奥义最多保存十五个技能。"""
    __tablename__ = "aoyi"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, index=True, nullable=False)
    level = Column(Integer, nullable=True)
    color = Column(String, nullable=True)
    experience = Column(String, nullable=True)
    talent_value = Column(Float, nullable=True)
    talent_points = Column(Integer, nullable=False)
    physical_damage_aptitude = Column(Float, nullable=True)
    physical_damage = Column(Float, nullable=True)
    magic_damage_aptitude = Column(Float, nullable=True)
    magic_damage = Column(Float, nullable=True)
    physical_defense_aptitude = Column(Float, nullable=True)
    physical_defense = Column(Float, nullable=True)
    magic_defense_aptitude = Column(Float, nullable=True)
    magic_defense = Column(Float, nullable=True)
    skill_1 = Column(String, nullable=True)
    skill_2 = Column(String, nullable=True)
    skill_3 = Column(String, nullable=True)
    skill_4 = Column(String, nullable=True)
    skill_5 = Column(String, nullable=True)
    skill_6 = Column(String, nullable=True)
    skill_7 = Column(String, nullable=True)
    skill_8 = Column(String, nullable=True)
    skill_9 = Column(String, nullable=True)
    skill_10 = Column(String, nullable=True)
    skill_11 = Column(String, nullable=True)
    skill_12 = Column(String, nullable=True)
    skill_13 = Column(String, nullable=True)
    skill_14 = Column(String, nullable=True)
    skill_15 = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    record_date = Column(Date, nullable=False, server_default=func.current_date())
    created_at = Column(DateTime, server_default=func.now())
