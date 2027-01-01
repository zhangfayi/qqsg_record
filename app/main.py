from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import text
from app.database import engine, Base
from app.models.aoyi import Aoyi
from app.models.lingshou import Lingshou
from app.models.lingpo import Lingpo
from app.models.lingzhu import Lingzhu
from app.models.option_item import OptionItem
from app.models.other_item import OtherItem
from app.models.partner import Partner
from app.models.purchase import Purchase
from app.routers import aoyi
from app.routers import equipment
from app.routers import lingshou
from app.routers import lingpo
from app.routers import lingzhu
from app.routers import options
from app.routers import other_items
from app.routers import partners
from app.routers import purchases
from app.routers import yuanshen
import os

# FastAPI 应用入口：准备数据库、注册路由，再挂载前端静态文件。
DEMO_MODE = os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes", "on"}
DEMO_ALLOWED_POST_PATHS = {
    "/equipment/ocr",
    "/yuanshen/ocr",
    "/aoyi/ocr",
}


def ensure_equipment_columns():
    """给旧 SQLite 装备表补新增列；大型项目通常会用 Alembic 做迁移。"""
    columns = {
        "remodel_type": "VARCHAR",
        "magic_attack_min": "INTEGER",
        "magic_attack_max": "INTEGER",
        "damage_bonus": "INTEGER",
        "remodel_attr": "VARCHAR",
        "remodel_attr_level": "INTEGER",
        "four_damage": "INTEGER",
        "top_magic_defense": "INTEGER",
        "top_physical_defense": "INTEGER",
        "top_guard_resist_level": "INTEGER",
        "top_physical_defense_bonus": "INTEGER",
        "top_magic_defense_bonus": "INTEGER",
        "top_remodel_attr_level": "INTEGER",
        "top_four_symbol": "INTEGER",
        "helmet_physical_defense": "INTEGER",
        "helmet_magic_defense": "INTEGER",
        "helmet_constitution": "INTEGER",
        "helmet_physical_defense_bonus": "INTEGER",
        "helmet_magic_defense_bonus": "INTEGER",
        "helmet_remodel_attr": "VARCHAR",
        "helmet_remodel_attr_level": "INTEGER",
        "helmet_four_symbol": "INTEGER",
        "glove_strength": "INTEGER",
        "glove_speed_resist_level": "INTEGER",
        "glove_damage_bonus": "INTEGER",
        "glove_crit_damage_level": "INTEGER",
        "glove_four_symbol": "INTEGER",
        "bottom_physical_defense": "INTEGER",
        "bottom_magic_defense": "INTEGER",
        "bottom_constitution": "INTEGER",
        "bottom_physical_defense_bonus": "INTEGER",
        "bottom_magic_defense_bonus": "INTEGER",
        "bottom_fairy_spell_level": "INTEGER",
        "bottom_four_symbol": "INTEGER",
        "shoe_speed": "INTEGER",
        "shoe_jump": "INTEGER",
        "shoe_evasion": "INTEGER",
        "shoe_remodel_attr": "VARCHAR",
        "shoe_bind_level": "INTEGER",
        "shoe_four_symbol": "INTEGER",
        "mask_explosion_hole": "INTEGER",
        "accessory_strength": "INTEGER",
        "accessory_explosion_hole": "INTEGER",
        "accessory_speed": "INTEGER",
        "accessory_jump": "INTEGER",
        "wing_explosion_hole": "INTEGER",
        "talisman_explosion_hole": "INTEGER",
        "talisman_note": "INTEGER",
        "enhance_level": "INTEGER",
        "open_holes": "INTEGER",
        "hole_status": "VARCHAR",
        "prestige": "INTEGER",
        "old_prestige": "INTEGER",
        "inlay": "TEXT",
        "creator": "VARCHAR",
        "life": "INTEGER",
        "skill_attr_name": "VARCHAR",
        "skill_attr_level": "INTEGER",
        "riyue_skill_level": "INTEGER",
        "base_hit": "INTEGER",
        "intelligence": "INTEGER",
        "yao_resist_level": "INTEGER",
        "stamina": "INTEGER",
        "agility": "INTEGER",
        "blood_bonus": "INTEGER",
        "xuanli_bonus": "INTEGER",
        "remodel_hit": "INTEGER",
        "ningshen_level": "INTEGER",
        "raw_basic_attrs": "TEXT",
        "raw_remodel_attrs": "TEXT",
        "raw_main_attr": "TEXT",
    }
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(equipment)"))}
        for column, column_type in columns.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE equipment ADD COLUMN {column} {column_type}"))


def ensure_yuanshen_columns():
    """兼容旧数据库：为元神表补技能和特技列。"""
    columns = {
        "skill_1": "VARCHAR",
        "skill_2": "VARCHAR",
        "skill_3": "VARCHAR",
        "skill_4": "VARCHAR",
        "skill_5": "VARCHAR",
        "special_1": "VARCHAR",
        "special_2": "VARCHAR",
        "special_3": "VARCHAR",
        "level": "INTEGER",
        "tier": "INTEGER",
        "rating": "VARCHAR",
        "luck": "INTEGER",
        "four_symbol": "VARCHAR",
        "remaining_points": "INTEGER",
        "essence": "INTEGER",
        "total_fusion": "INTEGER",
        "physical_attack_growth_value": "FLOAT",
        "magic_attack_growth_value": "FLOAT",
        "physical_defense_growth_value": "FLOAT",
        "magic_defense_growth_value": "FLOAT",
        "attack_match_growth_value": "FLOAT",
        "defense_match_growth_value": "FLOAT",
        "physical_attack_percent": "FLOAT",
        "magic_attack_percent": "FLOAT",
        "physical_defense_percent": "FLOAT",
        "magic_defense_percent": "FLOAT",
        "attack_match_percent": "FLOAT",
        "defense_match_percent": "FLOAT",
        "physical_attack_base_points": "FLOAT",
        "magic_attack_base_points": "FLOAT",
        "physical_defense_base_points": "FLOAT",
        "magic_defense_base_points": "FLOAT",
        "attack_match_base_points": "FLOAT",
        "defense_match_base_points": "FLOAT",
        "physical_attack_extra_points": "FLOAT",
        "magic_attack_extra_points": "FLOAT",
        "physical_defense_extra_points": "FLOAT",
        "magic_defense_extra_points": "FLOAT",
        "attack_match_extra_points": "FLOAT",
        "defense_match_extra_points": "FLOAT",
        "physical_attack_pill": "FLOAT",
        "magic_attack_pill": "FLOAT",
        "physical_defense_pill": "FLOAT",
        "magic_defense_pill": "FLOAT",
        "physical_attack_rating": "VARCHAR",
        "magic_attack_rating": "VARCHAR",
        "physical_defense_rating": "VARCHAR",
        "magic_defense_rating": "VARCHAR",
        "attack_match_rating": "VARCHAR",
        "defense_match_rating": "VARCHAR",
    }
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(yuanshen)"))}
        for column, column_type in columns.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE yuanshen ADD COLUMN {column} {column_type}"))


def ensure_lingshou_columns():
    """兼容旧数据库：为灵兽表补等级和技能列。"""
    columns = {
        "level": "INTEGER",
        "experience": "INTEGER",
        "max_level": "INTEGER",
        "mutation_color_code": "VARCHAR",
        "name_color_code": "VARCHAR",
        "raw_attrs": "VARCHAR",
        "skill_1": "VARCHAR",
        "skill_level_1": "INTEGER",
        "skill_2": "VARCHAR",
        "skill_level_2": "INTEGER",
        "skill_3": "VARCHAR",
        "skill_level_3": "INTEGER",
        "skill_4": "VARCHAR",
        "skill_level_4": "INTEGER",
    }
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(lingshou)"))}
        for column, column_type in columns.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE lingshou ADD COLUMN {column} {column_type}"))


def ensure_lingpo_columns():
    """兼容旧数据库：为灵魄表补解码导入新增的明细列。"""
    columns = {
        "opened_attr": "VARCHAR",
        "experience": "INTEGER",
        "effect": "VARCHAR",
    }
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(lingpo)"))}
        for column, column_type in columns.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE lingpo ADD COLUMN {column} {column_type}"))
        conn.execute(text("UPDATE lingpo SET advanced = 1 WHERE advanced = 0"))


def ensure_aoyi_columns():
    """兼容旧数据库：为奥义表补解码导入新增的明细列。"""
    columns = {
        "level": "INTEGER",
        "color": "VARCHAR",
        "experience": "VARCHAR",
        "talent_value": "FLOAT",
        "physical_damage_aptitude": "FLOAT",
        "magic_damage_aptitude": "FLOAT",
        "physical_defense_aptitude": "FLOAT",
        "magic_defense_aptitude": "FLOAT",
    }
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(aoyi)"))}
        for column, column_type in columns.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE aoyi ADD COLUMN {column} {column_type}"))


def ensure_partner_columns():
    """兼容旧数据库：为子女成本表补后续新增的明细列。"""
    columns = {
        "passive_open_cost": "FLOAT DEFAULT 0",
        "passive_class_cost": "FLOAT DEFAULT 0",
        "discount": "FLOAT",
        "discounted_total_cost": "FLOAT",
        "level_detail": "TEXT",
        "marrow_detail": "TEXT",
        "active_skill_detail": "TEXT",
        "passive_skill_detail": "TEXT",
    }
    with engine.begin() as conn:
        existing = {row[1] for row in conn.execute(text("PRAGMA table_info(partners)"))}
        for column, column_type in columns.items():
            if column not in existing:
                conn.execute(text(f"ALTER TABLE partners ADD COLUMN {column} {column_type}"))


# create_all() 会创建不存在的表，但不会给已有表自动添加新列。
# Demo 模式也需要执行这些轻量迁移，否则新页面/新字段在展示库里会缺表缺列；
# 访客写入仍由下面的只读中间件拦截。
Base.metadata.create_all(bind=engine)
ensure_equipment_columns()
ensure_yuanshen_columns()
ensure_lingpo_columns()
ensure_aoyi_columns()
ensure_lingshou_columns()
ensure_partner_columns()

app = FastAPI(title="QQ三国价格记录系统", version="2.0.0")


@app.middleware("http")
async def enforce_demo_read_only(request: Request, call_next):
    """演示环境只允许读取数据，但仍允许不会写数据库的 OCR 请求。"""
    method = request.method.upper()
    is_ocr_request = method == "POST" and request.url.path in DEMO_ALLOWED_POST_PATHS
    if DEMO_MODE and method not in {"GET", "HEAD", "OPTIONS"} and not is_ocr_request:
        return JSONResponse(
            status_code=403,
            content={"detail": "Demo 模式为只读展示，不能修改数据"},
        )
    return await call_next(request)


# 每个 include_router 都把一个业务模块的 URL 注册到同一个 FastAPI 应用。
app.include_router(equipment.router)
app.include_router(yuanshen.router)
app.include_router(lingpo.router)
app.include_router(lingzhu.router)
app.include_router(aoyi.router)
app.include_router(lingshou.router)
app.include_router(other_items.router)
app.include_router(partners.router)
app.include_router(purchases.router)
app.include_router(options.router)

# 直连 Demo 端口时没有 nginx 帮忙剥掉 /qqsgrecord 前缀，所以这里额外注册
# 一套带前缀的只读/查询路由。原来的根路径路由保持不变，不影响正式部署。
QQSGRECORD_PREFIX = "/qqsgrecord"
app.include_router(equipment.router, prefix=QQSGRECORD_PREFIX)
app.include_router(yuanshen.router, prefix=QQSGRECORD_PREFIX)
app.include_router(lingpo.router, prefix=QQSGRECORD_PREFIX)
app.include_router(lingzhu.router, prefix=QQSGRECORD_PREFIX)
app.include_router(aoyi.router, prefix=QQSGRECORD_PREFIX)
app.include_router(lingshou.router, prefix=QQSGRECORD_PREFIX)
app.include_router(other_items.router, prefix=QQSGRECORD_PREFIX)
app.include_router(partners.router, prefix=QQSGRECORD_PREFIX)
app.include_router(purchases.router, prefix=QQSGRECORD_PREFIX)
app.include_router(options.router, prefix=QQSGRECORD_PREFIX)

static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
# 浏览器访问 /static/... 时，由 FastAPI 直接返回前端文件。
app.mount("/static", StaticFiles(directory=static_dir), name="static")
debug_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "debug")
os.makedirs(debug_dir, exist_ok=True)
app.mount("/debug", StaticFiles(directory=debug_dir), name="debug")


@app.get("/")
def root():
    """返回单页前端入口。"""
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/qqsgrecord")
def qqsgrecord_redirect():
    """直连 Demo 端口时，也允许访问 /qqsgrecord。"""
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/qqsgrecord/")
def qqsgrecord_root():
    """直连 Demo 端口时，也允许访问 /qqsgrecord/。"""
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.get("/demo-status")
def demo_status():
    """让前端知道当前是否处于只读演示模式。"""
    return {"demo_mode": DEMO_MODE}
