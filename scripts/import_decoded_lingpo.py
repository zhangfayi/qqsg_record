#!/usr/bin/env python3
"""Import decoded lingpo search results into qqsg_equipment.db."""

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
LINGPO_EXTRA_COLUMNS = {
    "opened_attr": "VARCHAR",
    "experience": "INTEGER",
    "effect": "VARCHAR",
}

SECTION_KEYS = ("shopInitData", "boothInitData", "consignmentInitData")
KNOWN_SX_KEYS = {"等级", "进阶", "经验", "开灵", "类型", "名称", "效果", "颜色"}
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
    "consignmentInitData": set(),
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


def normalize_opened(value: Any) -> int:
    if value in (None, "", 0, "0", "未开", "未开灵"):
        return 0
    return 1


def normalize_name(name: str, lingpo_type: str) -> str:
    if name == "博学之灵" and lingpo_type in {"利刃", "坚盾", "灵啸"}:
        return f"{name}-{lingpo_type}"
    return name


def normalize_advanced(value: Any, level: int) -> int:
    parsed = parse_int(value)
    if parsed is not None and parsed > 0:
        return parsed
    if level >= 40:
        return 3
    if level >= 20:
        return 2
    return 1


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


def map_decoded_to_lingpo(record: dict[str, Any]) -> dict[str, Any]:
    item = record["item"]
    sx = record["sx"]
    level = parse_int(sx.get("等级")) or 0
    lingpo_type = str(sx.get("类型") or "").strip()
    name = str(sx.get("名称") or item.get("wpm") or "").strip()
    opened_attr = str(sx.get("开灵") or "").strip() or None
    return {
        "type": lingpo_type,
        "name": normalize_name(name, lingpo_type),
        "color": str(sx.get("颜色") or item.get("wpys") or "").strip(),
        "level": level,
        "advanced": normalize_advanced(sx.get("进阶"), level),
        "opened": normalize_opened(sx.get("开灵")),
        "opened_attr": opened_attr,
        "experience": parse_int(sx.get("经验")),
        "effect": str(sx.get("效果") or "").strip() or None,
        "price": float(parse_int(item.get("jg")) or 0),
        "record_date": record["record_date"],
    }


def table_columns(conn: sqlite3.Connection) -> set[str]:
    return {row[1] for row in conn.execute("PRAGMA table_info(lingpo)").fetchall()}


def ensure_lingpo_columns(conn: sqlite3.Connection) -> list[str]:
    columns = table_columns(conn)
    added: list[str] = []
    for column, column_type in LINGPO_EXTRA_COLUMNS.items():
        if column in columns:
            continue
        conn.execute(f"ALTER TABLE lingpo ADD COLUMN {column} {column_type}")
        added.append(column)
    conn.execute("UPDATE lingpo SET advanced = 1 WHERE advanced = 0")
    conn.commit()
    return added


def find_existing_row_id(conn: sqlite3.Connection, row: dict[str, Any]) -> int | None:
    result = conn.execute(
        """
        SELECT id FROM lingpo
        WHERE type = ?
          AND name = ?
          AND color = ?
          AND level = ?
          AND advanced = ?
          AND opened = ?
          AND price = ?
          AND record_date = ?
        LIMIT 1
        """,
        (
            row["type"],
            row["name"],
            row["color"],
            row["level"],
            row["advanced"],
            row["opened"],
            row["price"],
            row["record_date"],
        ),
    ).fetchone()
    return int(result[0]) if result else None


def update_extra_fields(conn: sqlite3.Connection, row_id: int, row: dict[str, Any]) -> bool:
    updates = {
        field: row.get(field)
        for field in ("opened_attr", "experience", "effect")
        if row.get(field) is not None
    }
    if not updates:
        return False
    names = list(updates.keys())
    assignments = ", ".join([f"{name} = ?" for name in names])
    conn.execute(
        f"UPDATE lingpo SET {assignments} WHERE id = ?",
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
        known_source_fields = SOURCE_FIELDS.get(section, set())
        for key, value in record["item"].items():
            if key not in known_source_fields and value not in ("", None):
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
        for field in ("type", "name", "color", "level", "advanced", "opened"):
            value = row.get(field)
            if value is None or value == "":
                continue
            key = ("lingpo", field, str(value))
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
        if not row["type"] or not row["name"] or not row["color"] or not row["price"]:
            skipped += 1
            continue
        existing_id = find_existing_row_id(conn, row)
        if existing_id is not None:
            if update_extra_fields(conn, existing_id, row):
                updated += 1
            skipped += 1
            continue
        db_row = {key: value for key, value in row.items() if key in columns}
        names = list(db_row.keys())
        placeholders = ", ".join(["?"] * len(names))
        conn.execute(
            f"INSERT INTO lingpo ({', '.join(names)}) VALUES ({placeholders})",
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
    rows = [map_decoded_to_lingpo(record) for record in records]
    unmapped = collect_unmapped(records)

    print(f"Decoded files: {len(list(args.decoded_dir.glob('*.json')))}")
    print(f"Decoded records: {len(records)}")
    print("Type counts:", dict(Counter(row["type"] or "未识别类型" for row in rows)))
    print("Name counts:", dict(Counter(row["name"] or "未识别名称" for row in rows)))
    print("Color counts:", dict(Counter(row["color"] or "未识别颜色" for row in rows)))
    print("Level counts:", dict(Counter(row["level"] for row in rows)))
    print("Advanced counts:", dict(Counter(row["advanced"] for row in rows)))
    print("Opened counts:", dict(Counter(row["opened"] for row in rows)))

    with sqlite3.connect(args.db) as conn:
        added_columns = [] if args.dry_run else ensure_lingpo_columns(conn)
        present = sum(1 for row in rows if find_existing_row_id(conn, row) is not None)
        if args.dry_run:
            print("Dry run: database was not modified.")
            missing_columns = [column for column in LINGPO_EXTRA_COLUMNS if column not in table_columns(conn)]
            print(f"Missing lingpo columns: {missing_columns or 'none'}")
            print(f"Rows that already look present: {present}")
        else:
            print(f"Added lingpo columns: {', '.join(added_columns) if added_columns else 'none'}")
            inserted, updated, skipped, option_inserted = insert_rows(conn, rows)
            print(f"Inserted rows: {inserted}")
            print(f"Backfilled existing rows: {updated}")
            print(f"Skipped rows: {skipped}")
            print(f"Inserted option items: {option_inserted}")

    print_unmapped(unmapped)


if __name__ == "__main__":
    main()
