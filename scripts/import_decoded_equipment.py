#!/usr/bin/env python3
"""Import decoded equipment search results into qqsg_equipment.db.

The script is intentionally repeatable: it adds newly supported equipment
columns when they are missing, inserts records that are not present yet, and
backfills extra attributes for records that were imported by an older version.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DECODED_DIR = PROJECT_ROOT / "decoded_results"
DEFAULT_DB_PATH = PROJECT_ROOT / "qqsg_equipment.db"
DEFAULT_CATALOG_PATH = PROJECT_ROOT / " equipment.json"

QUALITY_MAP = {
    "橙": "橙色",
    "黄": "黄色",
    "绿": "绿色",
    "红": "红色",
    "蓝": "蓝色",
}

KNOWN_SX_KEYS = {
    "等级",
    "改造",
    "改造属性",
    "改造主属性",
    "基础属性",
    "名称",
    "颜色",
    "职业",
    "四象",
    "旧声望",
    "孔状态",
    "声望",
    "镶嵌",
    "强化",
    "开孔",
    "铸造者",
    "可改",
    "性别",
    "注灵",
}

EXTRA_COLUMNS = {
    "enhance_level": "INTEGER",
    "magic_attack_min": "INTEGER",
    "magic_attack_max": "INTEGER",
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

RAW_ATTR_FIELDS = {"raw_basic_attrs", "raw_remodel_attrs", "raw_main_attr"}
EXTRA_FIELDS = [field for field in EXTRA_COLUMNS.keys() if field not in RAW_ATTR_FIELDS]

BACKFILL_FIELDS = [
    *EXTRA_FIELDS,
    *RAW_ATTR_FIELDS,
    "accessory_strength",
    "accessory_speed",
    "accessory_jump",
]

BASE_EXTRA_ATTR_FIELDS = {
    "生命": "life",
    "命中": "base_hit",
    "智力": "intelligence",
    "妖法 抗性等级": "yao_resist_level",
    "体力": "stamina",
    "灵活": "agility",
}

REMODEL_EXTRA_ATTR_FIELDS = {
    "血气增加": "blood_bonus",
    "玄力增加": "xuanli_bonus",
    "命中": "remodel_hit",
}

PART_BASE_ATTR_FIELDS = {
    "头部": {
        "物防": "helmet_physical_defense",
        "魔防": "helmet_magic_defense",
        "体质": "helmet_constitution",
    },
    "上装": {
        "物防": "top_physical_defense",
        "魔防": "top_magic_defense",
        "禁卫 抗性等级": "top_guard_resist_level",
    },
    "手套": {
        "武力": "glove_strength",
        "奋迅 抗性等级": "glove_speed_resist_level",
    },
    "下装": {
        "物防": "bottom_physical_defense",
        "魔防": "bottom_magic_defense",
        "体质": "bottom_constitution",
    },
    "鞋子": {
        "速度": "shoe_speed",
        "跳跃": "shoe_jump",
    },
    "符咒": {
        "武力": "accessory_strength",
        "智力": "intelligence",
        "体质": "stamina",
        "生命": "life",
        "妖法 抗性等级": "yao_resist_level",
    },
    "首饰": {
        "武力": "accessory_strength",
        "智力": "intelligence",
        "速度": "accessory_speed",
        "跳跃": "accessory_jump",
        "生命": "life",
        "妖法 抗性等级": "yao_resist_level",
    },
}

PART_REMODEL_ATTR_FIELDS = {
    "头部": {
        "物防强化": "helmet_physical_defense_bonus",
        "魔防强化": "helmet_magic_defense_bonus",
    },
    "上装": {
        "物防强化": "top_physical_defense_bonus",
        "魔防强化": "top_magic_defense_bonus",
    },
    "手套": {
        "伤害强化": "glove_damage_bonus",
    },
    "下装": {
        "物防强化": "bottom_physical_defense_bonus",
        "魔防强化": "bottom_magic_defense_bonus",
    },
    "鞋子": {
        "回避": "shoe_evasion",
    },
}

PART_SUFFIX_RULES = [
    ("武器", ("剑", "弓", "扇", "杖")),
    ("头部", ("头盔", "皮帽", "头巾", "头冠", "帽")),
    ("上装", ("胸甲", "皮甲", "外套")),
    ("手套", ("护手", "手套")),
    ("下装", ("护腿", "皮裤", "长裙", "长裤")),
    ("鞋子", ("战靴", "皮靴", "长靴", "靴")),
    ("首饰", ("项链", "指环", "戒指")),
    ("面具", ("面具", "面")),
    ("符咒", ("符咒",)),
]

SOURCE_FIELDS = {
    "shopInitData": {
        "wyid",
        "shid",
        "dzm",
        "shmc",
        "dpid",
        "wpm",
        "wpys",
        "jg",
        "sl",
        "lx",
        "sx",
        "sjsj",
        "sameShop",
    },
    "boothInitData": {
        "ditu",
        "xian",
        "zuobiao",
        "twm",
        "tzm",
        "wpm",
        "wpys",
        "jg",
        "sl",
        "lx",
        "sx",
        "sjsj",
        "packUp",
        "sameBooth",
        "lsjg",
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decoded-dir", type=Path, default=DEFAULT_DECODED_DIR)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG_PATH)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only print import summary and unmapped attributes; do not write DB.",
    )
    return parser.parse_args()


def load_equipment_catalog(catalog_path: Path) -> dict[str, dict[str, Any]]:
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    return {
        str(item["name"]).strip(): {
            "level": parse_int(item.get("level")) or 0,
            "job": str(item.get("job") or "").strip(),
            "part": str(item.get("part") or "").strip(),
        }
        for item in data
        if item.get("name")
    }


def infer_part_from_name(name: str) -> str:
    for part, suffixes in PART_SUFFIX_RULES:
        if any(name.endswith(suffix) for suffix in suffixes):
            return part
    if name.startswith("符咒"):
        return "符咒"
    return ""


def compact_space(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def parse_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        match = re.search(r"-?\d+", str(value))
        return int(match.group(0)) if match else None


def parse_record_date(item: dict[str, Any], fallback_saved_at: str | None) -> str:
    for value in [item.get("sjsj"), fallback_saved_at]:
        if not value:
            continue
        text = str(value).replace("T", " ")
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(text[:19] if fmt.endswith("%S") else text[:10], fmt).date().isoformat()
            except ValueError:
                pass
    return date.today().isoformat()


def parse_sx(raw_sx: Any) -> dict[str, Any]:
    if isinstance(raw_sx, dict):
        return raw_sx
    if not raw_sx:
        return {}
    try:
        value = json.loads(raw_sx)
    except json.JSONDecodeError:
        return {"__sx_parse_error__": raw_sx}
    return value if isinstance(value, dict) else {"__sx_unexpected__": value}


def parse_attr_string(value: Any) -> dict[str, int]:
    """Parse strings like '物攻 +48,武力 +7' into {'物攻': 48, '武力': 7}."""
    result: dict[str, int] = {}
    if not value:
        return result
    for segment in re.split(r"[,，]", str(value)):
        segment = compact_space(segment)
        match = re.match(r"(.+?)\s*\+(-?\d+)", segment)
        if not match:
            continue
        name = compact_space(match.group(1))
        result[name] = int(match.group(2))
    return result


def parse_main_attr(value: Any) -> tuple[str | None, int | None]:
    if not value:
        return None, None
    text = compact_space(str(value))
    match = re.match(r"(.+?)\s*\+(-?\d+)", text)
    if not match:
        return text, None
    return compact_space(match.group(1)), int(match.group(2))


def parse_four_symbol(value: Any) -> int | None:
    if not value:
        return None
    match = re.search(r"\+(-?\d+)", str(value))
    return int(match.group(1)) if match else None


def normalize_job(value: Any, fallback: str = "") -> str:
    text = str(value or "").strip()
    text = text.strip("[]")
    if text == "仙术士":
        text = "仙术"
    if text == "全职业":
        text = "通用"
    return text or fallback or "通用"


def normalize_quality(item: dict[str, Any], sx: dict[str, Any]) -> str:
    raw = item.get("wpys") or sx.get("颜色") or ""
    return QUALITY_MAP.get(str(raw), str(raw) or "无")


def normalize_remodel_type(sx: dict[str, Any]) -> str | None:
    remodel = str(sx.get("改造") or "")
    if "鬼神" not in remodel:
        return remodel or None
    prestige = parse_int(sx.get("声望") or sx.get("旧声望"))
    if prestige is not None and prestige >= 400000:
        return "大鬼"
    return "小鬼"


def set_range(row: dict[str, Any], prefix: str, value: int | None) -> None:
    if value is None:
        return
    row[f"{prefix}_min"] = value
    row[f"{prefix}_max"] = value


def find_skill_attr(base_attrs: dict[str, int]) -> tuple[str | None, int | None]:
    for name, level in base_attrs.items():
        if not name.endswith(" 技能等级"):
            continue
        return name.removesuffix(" 技能等级"), level
    return None, None


def apply_attr_map(row: dict[str, Any], attrs: dict[str, int], attr_map: dict[str, str]) -> None:
    for attr_name, column in attr_map.items():
        value = attrs.get(attr_name)
        if value is not None:
            row[column] = value


def map_decoded_to_equipment(
    item: dict[str, Any],
    sx: dict[str, Any],
    record_date: str,
    catalog: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    name = str(sx.get("名称") or item.get("wpm") or "").strip()
    catalog_info = catalog.get(name, {})
    part = str(catalog_info.get("part") or "").strip() or infer_part_from_name(name)
    base_attrs = parse_attr_string(sx.get("基础属性"))
    remodel_attrs = parse_attr_string(sx.get("改造属性"))
    main_attr_name, main_attr_level = parse_main_attr(sx.get("改造主属性"))
    skill_attr_name, skill_attr_level = find_skill_attr(base_attrs)
    four_symbol = parse_four_symbol(sx.get("四象"))

    row: dict[str, Any] = {
        "name": name,
        "level": parse_int(sx.get("等级")) or parse_int(catalog_info.get("level")) or 0,
        "job": normalize_job(sx.get("职业"), str(catalog_info.get("job") or "")),
        "part": part,
        "quality": normalize_quality(item, sx),
        "remodel_type": normalize_remodel_type(sx),
        "attack_min": 0,
        "attack_max": 0,
        "price": float(parse_int(item.get("jg")) or 0),
        "record_date": record_date,
        "enhance_level": parse_int(sx.get("强化")),
        "open_holes": parse_int(sx.get("开孔")),
        "hole_status": compact_space(str(sx.get("孔状态") or "")) or None,
        "prestige": parse_int(sx.get("声望")),
        "old_prestige": parse_int(sx.get("旧声望")),
        "inlay": compact_space(str(sx.get("镶嵌") or "")) or None,
        "creator": compact_space(str(sx.get("铸造者") or "")) or None,
        "life": base_attrs.get("生命"),
        "skill_attr_name": skill_attr_name,
        "skill_attr_level": skill_attr_level,
        "riyue_skill_level": base_attrs.get("日月如箭 技能等级"),
        "base_hit": base_attrs.get("命中"),
        "intelligence": base_attrs.get("智力"),
        "yao_resist_level": base_attrs.get("妖法 抗性等级"),
        "stamina": base_attrs.get("体力"),
        "agility": base_attrs.get("灵活"),
        "blood_bonus": remodel_attrs.get("血气增加"),
        "xuanli_bonus": remodel_attrs.get("玄力增加"),
        "remodel_hit": remodel_attrs.get("命中"),
        "raw_basic_attrs": compact_space(str(sx.get("基础属性") or "")) or None,
        "raw_remodel_attrs": compact_space(str(sx.get("改造属性") or "")) or None,
        "raw_main_attr": compact_space(str(sx.get("改造主属性") or "")) or None,
    }

    if part == "武器":
        set_range(row, "attack", base_attrs.get("物攻"))
        set_range(row, "magic_attack", base_attrs.get("魔攻"))
        set_range(row, "strength", base_attrs.get("武力"))
        set_range(row, "crit", base_attrs.get("必伤"))
        set_range(row, "speed", base_attrs.get("奋迅 抗性等级"))
        row["damage_bonus"] = remodel_attrs.get("伤害强化")
        if main_attr_name:
            row["remodel_attr"] = {"致命一击": "致命"}.get(main_attr_name, main_attr_name)
            row["remodel_attr_level"] = main_attr_level
        row["four_damage"] = four_symbol
    elif part == "头部":
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["头部"])
        apply_attr_map(row, remodel_attrs, PART_REMODEL_ATTR_FIELDS["头部"])
        if main_attr_name:
            row["helmet_remodel_attr"] = main_attr_name.replace("抵抗", "")
            row["helmet_remodel_attr_level"] = main_attr_level
        row["helmet_four_symbol"] = four_symbol
    elif part == "上装":
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["上装"])
        apply_attr_map(row, remodel_attrs, PART_REMODEL_ATTR_FIELDS["上装"])
        if main_attr_name == "禁卫":
            row["top_remodel_attr_level"] = main_attr_level
        row["top_four_symbol"] = four_symbol
    elif part == "手套":
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["手套"])
        apply_attr_map(row, remodel_attrs, PART_REMODEL_ATTR_FIELDS["手套"])
        if main_attr_name == "必伤":
            row["glove_crit_damage_level"] = main_attr_level
        if main_attr_name == "宁神":
            row["ningshen_level"] = main_attr_level
        row["glove_four_symbol"] = four_symbol
    elif part == "下装":
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["下装"])
        apply_attr_map(row, remodel_attrs, PART_REMODEL_ATTR_FIELDS["下装"])
        if main_attr_name == "仙法":
            row["bottom_fairy_spell_level"] = main_attr_level
        row["bottom_four_symbol"] = four_symbol
    elif part == "鞋子":
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["鞋子"])
        apply_attr_map(row, remodel_attrs, PART_REMODEL_ATTR_FIELDS["鞋子"])
        if main_attr_name:
            row["shoe_remodel_attr"] = main_attr_name.replace("抵抗", "")
            row["shoe_bind_level"] = main_attr_level
        row["shoe_four_symbol"] = four_symbol
    elif part == "面具":
        set_range(row, "attack", base_attrs.get("物攻"))
        set_range(row, "magic_attack", base_attrs.get("魔攻"))
        set_range(row, "speed", base_attrs.get("奋迅 抗性等级"))
    elif part == "符咒":
        set_range(row, "attack", base_attrs.get("物攻"))
        set_range(row, "magic_attack", base_attrs.get("魔攻"))
        set_range(row, "speed", base_attrs.get("奋迅 抗性等级"))
        row["top_physical_defense"] = base_attrs.get("物防")
        row["top_magic_defense"] = base_attrs.get("魔防")
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["符咒"])
    elif part == "首饰":
        apply_attr_map(row, base_attrs, PART_BASE_ATTR_FIELDS["首饰"])

    return row


def iter_decoded_records(decoded_dir: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted(decoded_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        body = data.get("decoded_body") or {}
        for section in ("shopInitData", "boothInitData"):
            for item in body.get(section) or []:
                sx = parse_sx(item.get("sx"))
                record_date = parse_record_date(item, data.get("saved_at"))
                records.append({
                    "path": path,
                    "section": section,
                    "item": item,
                    "sx": sx,
                    "record_date": record_date,
                })
    return records


def collect_unmapped(records: list[dict[str, Any]]) -> dict[str, Counter[str]]:
    unmapped = {
        "sx_keys": Counter(),
        "source_fields": Counter(),
        "basic_attrs": Counter(),
        "remodel_attrs": Counter(),
        "main_attrs": Counter(),
    }
    mapped_basic = {
        "物攻", "魔攻", "武力", "必伤", "奋迅 抗性等级",
        *BASE_EXTRA_ATTR_FIELDS.keys(),
        *(name for attr_map in PART_BASE_ATTR_FIELDS.values() for name in attr_map),
    }
    mapped_remodel = {
        "伤害强化",
        *REMODEL_EXTRA_ATTR_FIELDS.keys(),
        *(name for attr_map in PART_REMODEL_ATTR_FIELDS.values() for name in attr_map),
    }
    mapped_main = {"致命一击", "眩晕抵抗", "恐惧抵抗", "禁卫", "必伤", "宁神", "仙法", "缚足抵抗", "僵直抵抗"}

    for record in records:
        section = record["section"]
        item = record["item"]
        sx = record["sx"]
        for key, value in sx.items():
            if key not in KNOWN_SX_KEYS and value not in ("", None, 0):
                unmapped["sx_keys"][key] += 1
        for key, value in item.items():
            if key not in SOURCE_FIELDS.get(section, set()) and value not in ("", None):
                unmapped["source_fields"][f"{section}.{key}"] += 1
        for name in parse_attr_string(sx.get("基础属性")):
            if name.endswith(" 技能等级"):
                continue
            if name not in mapped_basic:
                unmapped["basic_attrs"][name] += 1
        for name in parse_attr_string(sx.get("改造属性")):
            if name not in mapped_remodel:
                unmapped["remodel_attrs"][name] += 1
        main_name, _level = parse_main_attr(sx.get("改造主属性"))
        if main_name and main_name not in mapped_main:
            unmapped["main_attrs"][main_name] += 1
    return unmapped


def table_columns(conn: sqlite3.Connection) -> set[str]:
    return {row[1] for row in conn.execute("PRAGMA table_info(equipment)").fetchall()}


def ensure_equipment_columns(conn: sqlite3.Connection) -> list[str]:
    columns = table_columns(conn)
    added: list[str] = []
    for column, column_type in EXTRA_COLUMNS.items():
        if column in columns:
            continue
        conn.execute(f"ALTER TABLE equipment ADD COLUMN {column} {column_type}")
        added.append(column)
    conn.commit()
    return added


def find_existing_row_id(conn: sqlite3.Connection, row: dict[str, Any]) -> int | None:
    result = conn.execute(
        """
        SELECT id FROM equipment
        WHERE name = ?
          AND price = ?
          AND record_date = ?
          AND part = ?
          AND quality = ?
          AND COALESCE(remodel_type, '') = COALESCE(?, '')
        LIMIT 1
        """,
        (
            row["name"],
            row["price"],
            row["record_date"],
            row["part"],
            row["quality"],
            row.get("remodel_type"),
        ),
    ).fetchone()
    return int(result[0]) if result else None


def update_extra_fields(conn: sqlite3.Connection, row_id: int, row: dict[str, Any]) -> bool:
    updates = {
        field: row.get(field)
        for field in BACKFILL_FIELDS
        if row.get(field) is not None
    }
    if not updates:
        return False

    names = list(updates.keys())
    assignments = ", ".join([f"{name} = ?" for name in names])
    sql = f"UPDATE equipment SET {assignments} WHERE id = ?"
    conn.execute(sql, [updates[name] for name in names] + [row_id])
    return True


def save_extra_option_items(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> int:
    option_table_exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'option_items'"
    ).fetchone()
    if not option_table_exists:
        return 0

    inserted = 0
    seen: set[tuple[str, str, str]] = set()
    for row in rows:
        for field in EXTRA_FIELDS:
            value = row.get(field)
            if value is None or value == "":
                continue
            key = ("equipment", field, str(value))
            if key in seen:
                continue
            seen.add(key)
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO option_items (module, field, value)
                VALUES (?, ?, ?)
                """,
                key,
            )
            inserted += cursor.rowcount if cursor.rowcount is not None else 0
    return inserted


def insert_rows(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> tuple[int, int, int, int]:
    columns = table_columns(conn)
    inserted = 0
    skipped = 0
    updated = 0
    for raw_row in rows:
        row = {key: value for key, value in raw_row.items() if key in columns and value is not None}
        if not row.get("name") or not row.get("part") or not row.get("price"):
            skipped += 1
            continue
        existing_id = find_existing_row_id(conn, row)
        if existing_id is not None:
            if update_extra_fields(conn, existing_id, row):
                updated += 1
            skipped += 1
            continue
        names = list(row.keys())
        placeholders = ", ".join(["?"] * len(names))
        sql = f"INSERT INTO equipment ({', '.join(names)}) VALUES ({placeholders})"
        conn.execute(sql, [row[name] for name in names])
        inserted += 1
    option_inserted = save_extra_option_items(conn, rows)
    conn.commit()
    return inserted, updated, skipped, option_inserted


def print_unmapped(unmapped: dict[str, Counter[str]]) -> None:
    print("\nUnmapped decoded attributes:")
    for title, counter in unmapped.items():
        print(f"\n[{title}]")
        if not counter:
            print("  none")
            continue
        for key, count in counter.most_common():
            print(f"  {key}: {count}")


def main() -> None:
    args = parse_args()
    catalog = load_equipment_catalog(args.catalog)
    records = iter_decoded_records(args.decoded_dir)
    rows = [
        map_decoded_to_equipment(record["item"], record["sx"], record["record_date"], catalog)
        for record in records
    ]
    part_counts = Counter(row.get("part") or "未识别部位" for row in rows)
    job_counts = Counter(row.get("job") or "未识别职业" for row in rows)
    unmapped = collect_unmapped(records)

    print(f"Decoded files: {len(list(args.decoded_dir.glob('*.json')))}")
    print(f"Decoded records: {len(records)}")
    print(f"Catalog items: {len(catalog)}")
    print("Job counts:", dict(job_counts))
    print("Part counts:", dict(part_counts))

    with sqlite3.connect(args.db) as conn:
        if args.dry_run:
            print("Dry run: database was not modified.")
            missing_columns = [column for column in EXTRA_COLUMNS if column not in table_columns(conn)]
            present = 0
            updatable = 0
            for row in rows:
                existing_id = find_existing_row_id(conn, row)
                if existing_id is None:
                    continue
                present += 1
                if any(row.get(field) is not None for field in EXTRA_FIELDS):
                    updatable += 1
            print(f"Missing equipment columns: {missing_columns or 'none'}")
            print(f"Rows that already look present: {present}")
            print(f"Existing rows with extra attributes available for backfill: {updatable}")
        else:
            added_columns = ensure_equipment_columns(conn)
            if added_columns:
                print(f"Added equipment columns: {', '.join(added_columns)}")
            else:
                print("Added equipment columns: none")
            inserted, updated, skipped, option_inserted = insert_rows(conn, rows)
            print(f"Inserted rows: {inserted}")
            print(f"Backfilled existing rows: {updated}")
            print(f"Skipped rows: {skipped}")
            print(f"Inserted option items: {option_inserted}")

    print_unmapped(unmapped)


if __name__ == "__main__":
    main()
