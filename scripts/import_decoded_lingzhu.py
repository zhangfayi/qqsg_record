#!/usr/bin/env python3
"""Import decoded lingzhu search results into the lingzhu table."""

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
KNOWN_SX_KEYS = {
    "等级",
    "类型",
    "灵珠后段1",
    "灵珠后段2",
    "灵珠后段3",
    "灵珠前段1",
    "灵珠前段2",
    "灵珠前段3",
    "名称",
    "属性",
    "颜色",
}
SOURCE_FIELDS = {
    "shopInitData": {
        "wyid", "shid", "dzm", "shmc", "dpid", "wpm", "wpys", "jg", "sl", "lx", "sx", "sjsj",
        "sameShop", "ysdj", "ysrh", "yswg", "ysfg", "yswf", "ysff", "ysgp", "ysfp",
        "aydj", "aytfd", "lzqd1", "lzhd1", "lzqd2", "lzhd2", "lzqd3", "lzhd3",
        "lzzh1", "lzzh2", "lzzh3",
    },
    "boothInitData": {
        "ditu", "xian", "zuobiao", "twm", "tzm", "wpm", "wpys", "jg", "sl", "lx", "sx",
        "sjsj", "packUp", "sameBooth", "lsjg",
    },
    "consignmentInitData": {
        "wpm", "wpys", "jg", "sl", "lx", "sx", "sjsj", "jmr", "ye", "sysj",
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decoded-dir", type=Path, default=DEFAULT_DECODED_DIR)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--dry-run", action="store_true", help="Only print summary; do not write DB.")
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


def iter_decoded_records(decoded_dir: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted(decoded_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        body = data.get("decoded_body") or {}
        for section in SECTION_KEYS:
            for item in body.get(section) or []:
                sx = parse_sx(item.get("sx"))
                name = str(sx.get("名称") or item.get("wpm") or "")
                if not name.startswith("灵珠·"):
                    continue
                records.append({
                    "path": path,
                    "section": section,
                    "item": item,
                    "sx": sx,
                    "record_date": parse_record_date(item, data.get("saved_at")),
                })
    return records


def clean_text(value: Any) -> str:
    return str(value or "").strip()


def build_description(sx: dict[str, Any], item: dict[str, Any]) -> str:
    return clean_text(sx.get("属性"))


def map_decoded_to_other_item(record: dict[str, Any]) -> dict[str, Any]:
    item = record["item"]
    sx = record["sx"]
    return {
        "name": clean_text(sx.get("名称") or item.get("wpm")),
        "description": build_description(sx, item),
        "color": clean_text(sx.get("颜色") or item.get("wpys")),
        "type": clean_text(sx.get("类型")),
        "price": float(parse_int(item.get("jg")) or 0),
        "record_date": record["record_date"],
    }


def find_existing_row_id(conn: sqlite3.Connection, row: dict[str, Any]) -> int | None:
    cursor = conn.execute(
        """
        SELECT id FROM lingzhu
        WHERE name = ?
          AND COALESCE(color, '') = COALESCE(?, '')
          AND COALESCE(type, '') = COALESCE(?, '')
          AND description = ?
          AND price = ?
          AND record_date = ?
        LIMIT 1
        """,
        (row["name"], row["color"], row["type"], row["description"], row["price"], row["record_date"]),
    )
    found = cursor.fetchone()
    return int(found[0]) if found else None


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
    seen: set[tuple[str, str]] = set()
    for row in rows:
        for field in ("name", "color", "type"):
            value = row.get(field)
            key = (field, value)
            if not value or key in seen:
                continue
            seen.add(key)
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO option_items (module, field, value)
                VALUES ('lingzhu', ?, ?)
                """,
                key,
            )
            inserted += cursor.rowcount if cursor.rowcount is not None else 0
    return inserted


def ensure_lingzhu_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS lingzhu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR NOT NULL,
            color VARCHAR,
            type VARCHAR,
            description TEXT NOT NULL,
            price FLOAT NOT NULL,
            record_date DATE NOT NULL DEFAULT CURRENT_DATE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS ix_lingzhu_name ON lingzhu (name)")
    conn.execute("CREATE INDEX IF NOT EXISTS ix_lingzhu_color ON lingzhu (color)")
    conn.execute("CREATE INDEX IF NOT EXISTS ix_lingzhu_type ON lingzhu (type)")


def insert_rows(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> tuple[int, int, int]:
    ensure_lingzhu_table(conn)
    inserted = 0
    skipped = 0
    for row in rows:
        if not row["name"] or not row["description"] or not row["price"]:
            skipped += 1
            continue
        if find_existing_row_id(conn, row) is not None:
            skipped += 1
            continue
        conn.execute(
            """
            INSERT INTO lingzhu (name, color, type, description, price, record_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (row["name"], row["color"], row["type"], row["description"], row["price"], row["record_date"]),
        )
        inserted += 1
    option_inserted = save_option_items(conn, rows)
    conn.commit()
    return inserted, skipped, option_inserted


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
    rows = [map_decoded_to_other_item(record) for record in records]
    unmapped = collect_unmapped(records)

    print(f"Decoded files: {len({record['path'] for record in records})}")
    print(f"Decoded records: {len(records)}")
    print("Name counts:", dict(Counter(row["name"] for row in rows)))
    print("Color counts:", dict(Counter(row.get("color") or "无颜色" for row in rows)))
    print("Type counts:", dict(Counter(row.get("type") or "无类型" for row in rows)))

    with sqlite3.connect(args.db) as conn:
        ensure_lingzhu_table(conn)
        existing = sum(1 for row in rows if find_existing_row_id(conn, row) is not None)
        print(f"Rows that already look present: {existing}")
        if args.dry_run:
            print("Dry run: database was not modified.")
        else:
            inserted, skipped, option_inserted = insert_rows(conn, rows)
            print(f"Inserted rows: {inserted}")
            print(f"Skipped rows: {skipped}")
            print(f"Inserted option items: {option_inserted}")

    print_unmapped(unmapped)


if __name__ == "__main__":
    main()
