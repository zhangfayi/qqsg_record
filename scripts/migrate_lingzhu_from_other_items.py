#!/usr/bin/env python3
"""Copy existing lingzhu records from other_items into the lingzhu table."""

from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "qqsg_equipment.db"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--dry-run", action="store_true", help="Only print summary; do not write DB.")
    return parser.parse_args()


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


def parse_structured_description(description: str) -> tuple[str | None, str | None, str]:
    color_match = re.search(r"(?:^|；)颜色：([^；]+)", description)
    type_match = re.search(r"(?:^|；)类型：([^；]+)", description)
    attr_match = re.search(r"(?:^|；)属性：(.+)$", description)
    color = color_match.group(1).strip() if color_match else None
    item_type = type_match.group(1).strip() if type_match else None
    attr = attr_match.group(1).strip() if attr_match else description
    return color, item_type, attr


def exists(conn: sqlite3.Connection, row: sqlite3.Row) -> bool:
    found = conn.execute(
        """
        SELECT 1 FROM lingzhu
        WHERE name = ?
          AND COALESCE(color, '') = COALESCE(?, '')
          AND COALESCE(type, '') = COALESCE(?, '')
          AND description = ?
          AND price = ?
          AND record_date = ?
        LIMIT 1
        """,
        (row["name"], row["color"], row["type"], row["description"], row["price"], row["record_date"]),
    ).fetchone()
    return found is not None


def save_option_items(conn: sqlite3.Connection, rows: list[dict[str, object]]) -> int:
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
            if not value:
                continue
            key = (field, str(value))
            if key in seen:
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


def main() -> None:
    args = parse_args()
    with sqlite3.connect(args.db) as conn:
        conn.row_factory = sqlite3.Row
        ensure_lingzhu_table(conn)
        source_rows = conn.execute(
            """
            SELECT name, description, price, record_date
            FROM other_items
            WHERE name LIKE '灵珠·%'
            """
        ).fetchall()
        rows = []
        for source in source_rows:
            color, item_type, description = parse_structured_description(source["description"])
            rows.append({
                "name": source["name"],
                "color": color,
                "type": item_type,
                "description": description,
                "price": source["price"],
                "record_date": source["record_date"],
            })

        existing = sum(1 for row in rows if exists(conn, row))
        print(f"Source other_items rows: {len(source_rows)}")
        print(f"Rows that already look present: {existing}")
        if args.dry_run:
            print("Dry run: database was not modified.")
            return

        inserted = 0
        skipped = 0
        for row in rows:
            if exists(conn, row):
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
        print(f"Inserted rows: {inserted}")
        print(f"Skipped rows: {skipped}")
        print(f"Inserted option items: {option_inserted}")


if __name__ == "__main__":
    main()
