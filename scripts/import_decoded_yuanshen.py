#!/usr/bin/env python3
"""Import decoded yuanshen search results into qqsg_equipment.db.

The decoded files store most yuanshen details inside the ``sx`` JSON string.
This script keeps the old core fields, expands the optional detail fields, and
saves encountered values into ``option_items`` so the frontend dropdowns learn
from imported data.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DECODED_DIR = PROJECT_ROOT / "decoded_results"
DEFAULT_DB_PATH = PROJECT_ROOT / "qqsg_equipment.db"

GROWTH_RANGES = [
    ("白平庸", Decimal("0.000"), Decimal("1.124")),
    ("绿平庸", Decimal("1.125"), Decimal("1.249")),
    ("蓝平庸", Decimal("1.250"), Decimal("1.374")),
    ("紫平庸", Decimal("1.375"), Decimal("1.499")),
    ("白尚可", Decimal("1.500"), Decimal("1.624")),
    ("绿尚可", Decimal("1.625"), Decimal("1.749")),
    ("蓝尚可", Decimal("1.750"), Decimal("1.874")),
    ("紫尚可", Decimal("1.875"), Decimal("1.999")),
    ("白良好", Decimal("2.000"), Decimal("2.124")),
    ("绿良好", Decimal("2.125"), Decimal("2.249")),
    ("蓝良好", Decimal("2.250"), Decimal("2.374")),
    ("紫良好", Decimal("2.375"), Decimal("2.499")),
    ("白优秀", Decimal("2.500"), Decimal("2.624")),
    ("绿优秀", Decimal("2.625"), Decimal("2.749")),
    ("蓝优秀", Decimal("2.750"), Decimal("2.874")),
    ("紫优秀", Decimal("2.875"), Decimal("2.999")),
    ("白卓越", Decimal("3.000"), Decimal("3.124")),
    ("绿卓越", Decimal("3.125"), Decimal("3.249")),
    ("蓝卓越", Decimal("3.250"), Decimal("3.374")),
    ("紫卓越", Decimal("3.375"), Decimal("3.499")),
    ("白至尊", Decimal("3.500"), Decimal("3.624")),
    ("绿至尊", Decimal("3.625"), Decimal("3.749")),
    ("蓝至尊", Decimal("3.750"), Decimal("3.874")),
    ("紫至尊", Decimal("3.875"), Decimal("3.999")),
    ("白天人", Decimal("4.000"), Decimal("4.124")),
    ("绿天人", Decimal("4.125"), Decimal("4.249")),
    ("蓝天人", Decimal("4.250"), Decimal("4.374")),
    ("紫天人", Decimal("4.375"), Decimal("4.499")),
    ("白无双", Decimal("4.500"), Decimal("4.624")),
    ("绿无双", Decimal("4.625"), Decimal("4.749")),
    ("蓝无双", Decimal("4.750"), Decimal("4.874")),
    ("紫无双", Decimal("4.875"), Decimal("5.000")),
    ("白修罗", Decimal("5.001"), Decimal("5.188")),
    ("绿修罗", Decimal("5.188"), Decimal("5.312")),
    ("蓝修罗", Decimal("5.313"), Decimal("5.438")),
    ("紫修罗", Decimal("5.438"), Decimal("5.562")),
]

SECTION_KEYS = ("shopInitData", "boothInitData", "consignmentInitData")
KNOWN_SX_KEYS = {
    "名称",
    "等级",
    "阶层",
    "评价",
    "幸运",
    "四象",
    "剩余点",
    "精粹",
    "融合",
    "总融合",
    "技能",
    "特技",
}

GROWTH_GROUPS = {
    "physical_attack": ("物攻", "physical_attack_growth"),
    "magic_attack": ("法攻", "magic_attack_growth"),
    "physical_defense": ("物防", "physical_defense_growth"),
    "magic_defense": ("法防", "magic_defense_growth"),
    "attack_match": ("攻配", "attack_match_growth"),
    "defense_match": ("防配", "defense_match_growth"),
}

YUANSHEN_EXTRA_COLUMNS = {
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

IMPORT_COLUMNS = [
    "name",
    "physical_attack_growth",
    "magic_attack_growth",
    "physical_defense_growth",
    "magic_defense_growth",
    "attack_match_growth",
    "defense_match_growth",
    "skill_1",
    "skill_2",
    "skill_3",
    "skill_4",
    "skill_5",
    "special_1",
    "special_2",
    "special_3",
    "fusion",
    *YUANSHEN_EXTRA_COLUMNS.keys(),
    "price",
    "record_date",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decoded-dir", type=Path, default=DEFAULT_DECODED_DIR)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--dry-run", action="store_true", help="Parse only; do not write database.")
    return parser.parse_args()


def parse_sx(raw: Any) -> dict[str, Any]:
    if not raw:
        return {}
    if isinstance(raw, dict):
        return raw
    try:
        parsed = json.loads(str(raw))
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def strip_color_code(value: Any) -> str:
    text = str(value or "").strip()
    return re.sub(r"^/C\d+", "", text).strip()


def split_names(value: Any) -> list[str]:
    text = strip_color_code(value)
    if not text:
        return []
    return [item.strip() for item in re.split(r"[,，、\s]+", text) if item.strip()]


def parse_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    match = re.search(r"-?\d+", str(value))
    return int(match.group(0)) if match else None


def parse_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    match = re.search(r"-?\d+(?:\.\d+)?", str(value))
    return float(match.group(0)) if match else None


def parse_percent(value: Any) -> float | None:
    return parse_float(str(value).replace("%", "")) if value is not None else None


def growth_label(value: Any) -> str | None:
    raw_value = parse_float(value)
    if raw_value is None:
        return None
    decimal_value = Decimal(str(raw_value))
    for label, minimum, maximum in GROWTH_RANGES:
        if minimum <= decimal_value <= maximum:
            return label
    return None


def combined_growth_label(growth_value: Any, pill_value: Any = None) -> str | None:
    growth = parse_float(growth_value)
    if growth is None:
        return None
    pill = parse_float(pill_value) or 0
    return growth_label(growth + pill)


def parse_record_date(value: Any) -> str:
    text = str(value or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d"):
        try:
            return datetime.strptime(text[:19], fmt).date().isoformat()
        except ValueError:
            pass
    return date.today().isoformat()


def load_decoded_records(decoded_dir: Path) -> tuple[list[dict[str, Any]], Counter, dict[str, set[str]], set[str]]:
    records: list[dict[str, Any]] = []
    section_counts: Counter = Counter()
    source_fields: dict[str, set[str]] = defaultdict(set)
    sx_keys: set[str] = set()
    for path in sorted(decoded_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"Skip invalid JSON: {path} ({exc})")
            continue
        if isinstance(payload, dict):
            body = payload.get("decoded_body") or payload.get("body")
        else:
            body = payload
        if not isinstance(body, dict):
            continue
        for section in SECTION_KEYS:
            items = body.get(section) or []
            if not isinstance(items, list):
                continue
            section_counts[section] += len(items)
            for item in items:
                if not isinstance(item, dict):
                    continue
                source_fields[section].update(item.keys())
                sx = parse_sx(item.get("sx"))
                sx_keys.update(sx.keys())
                parsed = build_yuanshen_row(item, sx)
                if parsed:
                    records.append(parsed)
    return records, section_counts, source_fields, sx_keys


def build_yuanshen_row(item: dict[str, Any], sx: dict[str, Any]) -> dict[str, Any] | None:
    name = strip_color_code(sx.get("名称") or item.get("wpm"))
    price = parse_float(item.get("jg"))
    if not name or price is None:
        return None

    row: dict[str, Any] = {column: None for column in IMPORT_COLUMNS}
    row.update(
        {
            "name": name,
            "price": price,
            "record_date": parse_record_date(item.get("sjsj")),
            "level": parse_int(sx.get("等级") or item.get("ysdj")),
            "tier": parse_int(sx.get("阶层") or item.get("aydj")),
            "rating": strip_color_code(sx.get("评价")) or None,
            "luck": parse_int(sx.get("幸运")),
            "four_symbol": strip_color_code(sx.get("四象")) or None,
            "remaining_points": parse_int(sx.get("剩余点") or item.get("aytfd")),
            "essence": parse_int(sx.get("精粹")),
        }
    )
    total_fusion = parse_int(sx.get("总融合") or sx.get("融合") or item.get("ysrh"))
    row["fusion"] = total_fusion
    row["total_fusion"] = total_fusion

    for prefix, (label, growth_field) in GROWTH_GROUPS.items():
        raw_growth = sx.get(f"{label}成长")
        raw_pill = sx.get(f"{label}丸子")
        row[growth_field] = combined_growth_label(raw_growth, raw_pill)
        row[f"{prefix}_growth_value"] = parse_float(raw_growth)
        row[f"{prefix}_percent"] = parse_percent(sx.get(f"{label}百分比"))
        row[f"{prefix}_base_points"] = parse_float(sx.get(f"{label}基础点"))
        row[f"{prefix}_extra_points"] = parse_float(sx.get(f"{label}附加点"))
        row[f"{prefix}_rating"] = strip_color_code(sx.get(f"{label}评价")) or None
        if f"{prefix}_pill" in YUANSHEN_EXTRA_COLUMNS:
            row[f"{prefix}_pill"] = parse_float(raw_pill)

    skills = split_names(sx.get("技能"))
    specials = split_names(sx.get("特技"))
    for index, skill in enumerate(skills[:5], start=1):
        row[f"skill_{index}"] = skill
    for index, special in enumerate(specials[:3], start=1):
        row[f"special_{index}"] = special
    return row


def ensure_yuanshen_columns(conn: sqlite3.Connection) -> list[str]:
    existing = {row[1] for row in conn.execute("PRAGMA table_info(yuanshen)")}
    added: list[str] = []
    for column, column_type in YUANSHEN_EXTRA_COLUMNS.items():
        if column not in existing:
            conn.execute(f"ALTER TABLE yuanshen ADD COLUMN {column} {column_type}")
            added.append(column)
    return added


def insert_or_update_row(conn: sqlite3.Connection, row: dict[str, Any]) -> str:
    duplicate = conn.execute(
        """
        SELECT id FROM yuanshen
        WHERE name = ?
          AND price = ?
          AND record_date = ?
          AND COALESCE(level, -1) = COALESCE(?, -1)
          AND COALESCE(tier, -1) = COALESCE(?, -1)
          AND COALESCE(fusion, -1) = COALESCE(?, -1)
        LIMIT 1
        """,
        (row["name"], row["price"], row["record_date"], row["level"], row["tier"], row["fusion"]),
    ).fetchone()
    if duplicate:
        growth_columns = {growth_field for _prefix, (_label, growth_field) in GROWTH_GROUPS.items()}
        assignments = ", ".join(
            f"{column} = ?" if column in growth_columns else f"{column} = COALESCE({column}, ?)"
            for column in IMPORT_COLUMNS
            if column != "price"
        )
        values = [row[column] for column in IMPORT_COLUMNS if column != "price"]
        conn.execute(f"UPDATE yuanshen SET {assignments} WHERE id = ?", [*values, duplicate[0]])
        return "backfilled"

    placeholders = ", ".join("?" for _ in IMPORT_COLUMNS)
    conn.execute(
        f"INSERT INTO yuanshen ({', '.join(IMPORT_COLUMNS)}) VALUES ({placeholders})",
        [row[column] for column in IMPORT_COLUMNS],
    )
    return "inserted"


def save_option(conn: sqlite3.Connection, field: str, value: Any) -> bool:
    if value is None or value == "":
        return False
    conn.execute(
        """
        INSERT OR IGNORE INTO option_items (module, field, value)
        VALUES ('yuanshen', ?, ?)
        """,
        (field, str(value)),
    )
    return True


def save_options(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> int:
    before = conn.total_changes
    for row in rows:
        save_option(conn, "name", row.get("name"))
        for field in (
            "physical_attack_growth",
            "magic_attack_growth",
            "physical_defense_growth",
            "magic_defense_growth",
            "attack_match_growth",
            "defense_match_growth",
        ):
            save_option(conn, field, row.get(field))
        for index in range(1, 6):
            save_option(conn, "skill", row.get(f"skill_{index}"))
        for index in range(1, 4):
            save_option(conn, "special", row.get(f"special_{index}"))
        for field in YUANSHEN_EXTRA_COLUMNS:
            save_option(conn, field, row.get(field))
    return conn.total_changes - before


def print_summary(
    rows: list[dict[str, Any]],
    section_counts: Counter,
    source_fields: dict[str, set[str]],
    sx_keys: set[str],
    added_columns: list[str],
    result_counts: Counter,
    option_changes: int,
) -> None:
    names = Counter(row["name"] for row in rows)
    print(f"Parsed yuanshen records: {len(rows)}")
    print(f"Sections: {dict(section_counts)}")
    print(f"Names: {dict(names)}")
    print(f"DB rows: {dict(result_counts)}")
    print(f"Added columns: {added_columns or []}")
    print(f"Option rows changed: {option_changes}")

    extra_sx_keys = sorted(sx_keys - KNOWN_SX_KEYS - {f"{label}{suffix}" for label, _ in GROWTH_GROUPS.values() for suffix in ("成长", "百分比", "基础点", "附加点", "评价", "丸子")})
    print(f"Unmapped sx keys: {extra_sx_keys or []}")
    for section, fields in sorted(source_fields.items()):
        useful_fields = sorted(fields - {"sx"})
        print(f"Source fields in {section}: {useful_fields}")


def main() -> None:
    args = parse_args()
    rows, section_counts, source_fields, sx_keys = load_decoded_records(args.decoded_dir)
    added_columns: list[str] = []
    result_counts: Counter = Counter()
    option_changes = 0

    if not args.dry_run:
        conn = sqlite3.connect(args.db)
        try:
            added_columns = ensure_yuanshen_columns(conn)
            for row in rows:
                result_counts[insert_or_update_row(conn, row)] += 1
            option_changes = save_options(conn, rows)
            conn.commit()
        finally:
            conn.close()
    print_summary(rows, section_counts, source_fields, sx_keys, added_columns, result_counts, option_changes)


if __name__ == "__main__":
    main()
