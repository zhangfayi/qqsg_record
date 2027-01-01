#!/usr/bin/env python3
"""Import decoded aoyi search results into qqsg_equipment.db."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DECODED_DIR = PROJECT_ROOT / "decoded_results"
DEFAULT_DB_PATH = PROJECT_ROOT / "qqsg_equipment.db"

SECTION_KEYS = ("shopInitData", "boothInitData", "consignmentInitData")
KNOWN_SX_KEYS = {"等级", "技能", "经验", "名称", "天赋", "天赋点", "颜色", "资质"}
AOYI_EXTRA_COLUMNS = {
    "level": "INTEGER",
    "color": "VARCHAR",
    "experience": "VARCHAR",
    "talent_value": "FLOAT",
    "physical_damage_aptitude": "FLOAT",
    "magic_damage_aptitude": "FLOAT",
    "physical_defense_aptitude": "FLOAT",
    "magic_defense_aptitude": "FLOAT",
}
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
        "aydj",
        "aytfd",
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
    "consignmentInitData": set(),
}
QUALIFICATION_MAP = {
    "物伤": ("physical_damage_aptitude", "physical_damage"),
    "法伤": ("magic_damage_aptitude", "magic_damage"),
    "物防": ("physical_defense_aptitude", "physical_defense"),
    "法防": ("magic_defense_aptitude", "magic_defense"),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decoded-dir", type=Path, default=DEFAULT_DECODED_DIR)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only print import summary; do not write DB.",
    )
    return parser.parse_args()


def parse_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    if isinstance(value, int):
        return value
    match = re.search(r"-?\d+", str(value))
    return int(match.group(0)) if match else None


def parse_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, int | float):
        return float(value)
    match = re.search(r"-?\d+(?:\.\d+)?", str(value))
    return float(match.group(0)) if match else None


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


def parse_skills(value: Any) -> list[str]:
    skills: list[str] = []
    seen: set[str] = set()
    for group in str(value or "").split(";"):
        if ":" not in group:
            continue
        _job, raw_skills = group.split(":", 1)
        for skill in re.split(r"[,，]", raw_skills):
            skill = skill.strip()
            if not skill or skill in seen:
                continue
            skills.append(skill)
            seen.add(skill)
    return skills[:15]


def parse_qualifications(value: Any) -> dict[str, float]:
    result: dict[str, float] = {}
    for label, aptitude, percent in re.findall(
        r"(物伤|法伤|物防|法防)\s*:\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)",
        str(value or ""),
    ):
        aptitude_field, percent_field = QUALIFICATION_MAP[label]
        result[aptitude_field] = float(aptitude)
        result[percent_field] = float(percent)
    return result


def iter_decoded_records(decoded_dir: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted(decoded_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        body = data.get("decoded_body") or {}
        for section in SECTION_KEYS:
            for item in body.get(section) or []:
                sx = parse_sx(item.get("sx"))
                records.append({
                    "path": path,
                    "section": section,
                    "item": item,
                    "sx": sx,
                    "record_date": parse_record_date(item, data.get("saved_at")),
                })
    return records


def map_decoded_to_aoyi(record: dict[str, Any]) -> dict[str, Any]:
    item = record["item"]
    sx = record["sx"]
    row: dict[str, Any] = {
        "name": str(sx.get("名称") or item.get("wpm") or "").strip(),
        "level": parse_int(sx.get("等级")),
        "color": str(sx.get("颜色") or item.get("wpys") or "").strip() or None,
        "experience": str(sx.get("经验") or "").strip() or None,
        "talent_value": parse_float(sx.get("天赋")),
        "talent_points": parse_int(sx.get("天赋点")) or 0,
        "price": float(parse_int(item.get("jg")) or 0),
        "record_date": record["record_date"],
    }
    row.update(parse_qualifications(sx.get("资质")))
    for index, skill in enumerate(parse_skills(sx.get("技能")), start=1):
        row[f"skill_{index}"] = skill
    return row


def table_columns(conn: sqlite3.Connection) -> set[str]:
    return {row[1] for row in conn.execute("PRAGMA table_info(aoyi)").fetchall()}


def ensure_aoyi_columns(conn: sqlite3.Connection) -> list[str]:
    columns = table_columns(conn)
    added: list[str] = []
    for column, column_type in AOYI_EXTRA_COLUMNS.items():
        if column in columns:
            continue
        conn.execute(f"ALTER TABLE aoyi ADD COLUMN {column} {column_type}")
        added.append(column)
    conn.commit()
    return added


def skill_signature(row: dict[str, Any]) -> tuple[str, ...]:
    return tuple(row.get(f"skill_{index}") or "" for index in range(1, 16))


def find_existing_row_id(conn: sqlite3.Connection, row: dict[str, Any]) -> int | None:
    result = conn.execute(
        """
        SELECT * FROM aoyi
        WHERE name = ?
          AND price = ?
          AND record_date = ?
          AND talent_points = ?
        """,
        (row["name"], row["price"], row["record_date"], row["talent_points"]),
    ).fetchall()
    target_skills = skill_signature(row)
    for existing in result:
        columns = [description[0] for description in conn.execute("SELECT * FROM aoyi LIMIT 0").description]
        existing_row = dict(zip(columns, existing))
        if skill_signature(existing_row) == target_skills:
            return int(existing_row["id"])
    return None


def update_extra_fields(conn: sqlite3.Connection, row_id: int, row: dict[str, Any]) -> bool:
    fields = [
        "level",
        "color",
        "experience",
        "talent_value",
        *AOYI_EXTRA_COLUMNS.keys(),
    ]
    updates = {field: row.get(field) for field in fields if row.get(field) is not None}
    if not updates:
        return False
    names = list(dict.fromkeys(updates.keys()))
    assignments = ", ".join([f"{name} = ?" for name in names])
    conn.execute(
        f"UPDATE aoyi SET {assignments} WHERE id = ?",
        [updates[name] for name in names] + [row_id],
    )
    return True


def collect_unmapped(records: list[dict[str, Any]]) -> dict[str, Counter[str]]:
    unmapped = {"sx_keys": Counter(), "source_fields": Counter()}
    for record in records:
        section = record["section"]
        for key, value in record["sx"].items():
            if key not in KNOWN_SX_KEYS and value not in ("", None, 0):
                unmapped["sx_keys"][key] += 1
        for key, value in record["item"].items():
            if key not in SOURCE_FIELDS.get(section, set()) and value not in ("", None):
                unmapped["source_fields"][f"{section}.{key}"] += 1
    return unmapped


def save_option_items(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> int:
    option_table_exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'option_items'"
    ).fetchone()
    if not option_table_exists:
        return 0

    inserted = 0
    seen: set[tuple[str, str, str]] = set()
    for row in rows:
        values = [("name", row.get("name"))]
        values.extend(("skill", row.get(f"skill_{index}")) for index in range(1, 16))
        for field, value in values:
            if value is None or value == "":
                continue
            key = ("aoyi", field, str(value))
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
    updated = 0
    skipped = 0
    for row in rows:
        if not row["name"] or not row["price"]:
            skipped += 1
            continue
        existing_id = find_existing_row_id(conn, row)
        if existing_id is not None:
            if update_extra_fields(conn, existing_id, row):
                updated += 1
            skipped += 1
            continue
        db_row = {key: value for key, value in row.items() if key in columns and value is not None}
        names = list(db_row.keys())
        placeholders = ", ".join(["?"] * len(names))
        conn.execute(
            f"INSERT INTO aoyi ({', '.join(names)}) VALUES ({placeholders})",
            [db_row[name] for name in names],
        )
        inserted += 1
    option_inserted = save_option_items(conn, rows)
    conn.commit()
    return inserted, updated, skipped, option_inserted


def print_unmapped(unmapped: dict[str, Counter[str]]) -> None:
    print("\nUnmapped decoded fields:")
    for title, counter in unmapped.items():
        print(f"\n[{title}]")
        if not counter:
            print("  none")
            continue
        for key, count in counter.most_common():
            print(f"  {key}: {count}")


def main() -> None:
    args = parse_args()
    records = iter_decoded_records(args.decoded_dir)
    rows = [map_decoded_to_aoyi(record) for record in records]
    unmapped = collect_unmapped(records)

    print(f"Decoded files: {len(list(args.decoded_dir.glob('*.json')))}")
    print(f"Decoded records: {len(records)}")
    print("Name counts:", dict(Counter(row.get("name") or "未识别名称" for row in rows)))
    print("Talent point counts:", dict(Counter(row.get("talent_points") for row in rows)))
    print("Skill counts:", dict(Counter(skill for row in rows for skill in skill_signature(row) if skill)))

    with sqlite3.connect(args.db) as conn:
        added_columns = [] if args.dry_run else ensure_aoyi_columns(conn)
        present = sum(1 for row in rows if find_existing_row_id(conn, row) is not None)
        if args.dry_run:
            print("Dry run: database was not modified.")
            missing_columns = [column for column in AOYI_EXTRA_COLUMNS if column not in table_columns(conn)]
            print(f"Missing aoyi columns: {missing_columns or 'none'}")
            print(f"Rows that already look present: {present}")
        else:
            print(f"Added aoyi columns: {', '.join(added_columns) if added_columns else 'none'}")
            inserted, updated, skipped, option_inserted = insert_rows(conn, rows)
            print(f"Inserted rows: {inserted}")
            print(f"Backfilled existing rows: {updated}")
            print(f"Skipped rows: {skipped}")
            print(f"Inserted option items: {option_inserted}")

    print_unmapped(unmapped)


if __name__ == "__main__":
    main()
