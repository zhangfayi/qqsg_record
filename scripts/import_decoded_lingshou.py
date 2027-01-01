#!/usr/bin/env python3
"""Import decoded lingshou search results into qqsg_equipment.db."""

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
KNOWN_SX_KEYS = {"等级", "技能", "经验", "满级", "名称", "评价", "属性", "种类"}
LINGSHOU_EXTRA_COLUMNS = {
    "experience": "INTEGER",
    "max_level": "INTEGER",
    "mutation_color_code": "VARCHAR",
    "name_color_code": "VARCHAR",
    "raw_attrs": "VARCHAR",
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
COLOR_CODE_MAP = {
    "29": "绿色",
    "30": "蓝色",
    "71": "橙色",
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


def parse_colored_name(value: Any) -> dict[str, str | None]:
    text = str(value or "").strip()
    matches = re.findall(r"/C(\d+)([^/]+)", text)
    if len(matches) >= 2:
        mutation_code, mutation_effect = matches[0]
        name_code, name = matches[1]
        return {
            "mutation_effect": mutation_effect.strip(),
            "mutation_color_code": mutation_code,
            "mutation_color": COLOR_CODE_MAP.get(mutation_code, f"C{mutation_code}"),
            "name_color_code": name_code,
            "name": name.strip(),
        }
    clean = re.sub(r"/C\d+", "", text).strip()
    return {
        "mutation_effect": None,
        "mutation_color_code": None,
        "mutation_color": None,
        "name_color_code": None,
        "name": clean or None,
    }


def parse_skills(value: Any) -> list[tuple[str, int | None]]:
    skills: list[tuple[str, int | None]] = []
    for segment in re.split(r"[,，]", str(value or "")):
        segment = segment.strip()
        if not segment:
            continue
        match = re.match(r"(.+?)(\d+)级$", segment)
        if match:
            skills.append((match.group(1).strip(), int(match.group(2))))
        else:
            skills.append((segment, None))
    return skills[:4]


def compact_attrs(value: Any) -> str | None:
    text = str(value or "").strip()
    if not text:
        return None
    parts = []
    for segment in text.split(";"):
        segment = segment.strip().rstrip(",")
        if segment:
            parts.append(segment)
    return "；".join(parts) if parts else None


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


def map_decoded_to_lingshou(record: dict[str, Any]) -> dict[str, Any]:
    item = record["item"]
    sx = record["sx"]
    name_parts = parse_colored_name(sx.get("名称") or item.get("wpm"))
    row: dict[str, Any] = {
        "type": str(sx.get("种类") or "").strip(),
        "grade": str(sx.get("评价") or "").strip(),
        "name": name_parts["name"] or str(item.get("wpm") or "").strip(),
        "level": parse_int(sx.get("等级")),
        "experience": parse_int(sx.get("经验")),
        "max_level": 1 if str(sx.get("满级") or "").strip().upper() == "MAX" else 0,
        "mutation_effect": name_parts["mutation_effect"],
        "mutation_color": name_parts["mutation_color"],
        "mutation_color_code": name_parts["mutation_color_code"],
        "name_color_code": name_parts["name_color_code"],
        "raw_attrs": compact_attrs(sx.get("属性")),
        "price": float(parse_int(item.get("jg")) or 0),
        "record_date": record["record_date"],
    }
    # The existing table defines these two columns as NOT NULL. Some decoded
    # exact-search lingshou names do not include a mutation prefix, so keep them
    # as empty strings instead of NULL.
    row["mutation_effect"] = row["mutation_effect"] or ""
    row["mutation_color"] = row["mutation_color"] or ""
    for index, (skill, level) in enumerate(parse_skills(sx.get("技能")), start=1):
        row[f"skill_{index}"] = skill
        row[f"skill_level_{index}"] = level
    return row


def table_columns(conn: sqlite3.Connection) -> set[str]:
    return {row[1] for row in conn.execute("PRAGMA table_info(lingshou)").fetchall()}


def ensure_lingshou_columns(conn: sqlite3.Connection) -> list[str]:
    columns = table_columns(conn)
    added: list[str] = []
    for column, column_type in LINGSHOU_EXTRA_COLUMNS.items():
        if column in columns:
            continue
        conn.execute(f"ALTER TABLE lingshou ADD COLUMN {column} {column_type}")
        added.append(column)
    conn.commit()
    return added


def skill_signature(row: dict[str, Any]) -> tuple[str, ...]:
    values = []
    for index in range(1, 5):
        values.append(str(row.get(f"skill_{index}") or ""))
        values.append(str(row.get(f"skill_level_{index}") or ""))
    return tuple(values)


def find_existing_row_id(conn: sqlite3.Connection, row: dict[str, Any]) -> int | None:
    cursor = conn.execute(
        """
        SELECT * FROM lingshou
        WHERE type = ?
          AND grade = ?
          AND name = ?
          AND COALESCE(level, -1) = COALESCE(?, -1)
          AND COALESCE(mutation_effect, '') = COALESCE(?, '')
          AND COALESCE(mutation_color, '') = COALESCE(?, '')
          AND price = ?
          AND record_date = ?
        """,
        (
            row["type"],
            row["grade"],
            row["name"],
            row.get("level"),
            row.get("mutation_effect"),
            row.get("mutation_color"),
            row["price"],
            row["record_date"],
        ),
    )
    columns = [description[0] for description in cursor.description]
    for existing in cursor.fetchall():
        existing_row = dict(zip(columns, existing))
        if skill_signature(existing_row) == skill_signature(row):
            return int(existing_row["id"])
    return None


def update_extra_fields(conn: sqlite3.Connection, row_id: int, row: dict[str, Any]) -> bool:
    updates = {
        field: row.get(field)
        for field in LINGSHOU_EXTRA_COLUMNS
        if row.get(field) is not None
    }
    if not updates:
        return False
    names = list(updates.keys())
    assignments = ", ".join([f"{name} = ?" for name in names])
    conn.execute(
        f"UPDATE lingshou SET {assignments} WHERE id = ?",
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


def mutation_color_label(row: dict[str, Any]) -> str:
    if row.get("mutation_color"):
        return row["mutation_color"]
    if row.get("mutation_color_code"):
        return f"未识别颜色码{row['mutation_color_code']}"
    return "无颜色码"


def save_option_items(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> int:
    option_table_exists = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'option_items'"
    ).fetchone()
    if not option_table_exists:
        return 0

    inserted = 0
    seen: set[tuple[str, str, str]] = set()
    for row in rows:
        values = [
            ("type", row.get("type")),
            ("grade", row.get("grade")),
            ("name", row.get("name")),
            ("mutation", f"{row.get('mutation_color')}|{row.get('mutation_effect')}" if row.get("mutation_color") and row.get("mutation_effect") else None),
        ]
        values.extend(("skill", row.get(f"skill_{index}")) for index in range(1, 5))
        values.extend(("skill_level", row.get(f"skill_level_{index}")) for index in range(1, 5))
        for field, value in values:
            if value is None or value == "":
                continue
            key = ("lingshou", field, str(value))
            if key in seen:
                continue
            seen.add(key)
            meta = None
            if field == "name":
                meta = json.dumps({"type": row.get("type"), "grade": row.get("grade")}, ensure_ascii=False)
            cursor = conn.execute(
                """
                INSERT OR IGNORE INTO option_items (module, field, value, meta)
                VALUES (?, ?, ?, ?)
                """,
                (*key, meta),
            )
            inserted += cursor.rowcount if cursor.rowcount is not None else 0
    return inserted


def insert_rows(conn: sqlite3.Connection, rows: list[dict[str, Any]]) -> tuple[int, int, int, int]:
    columns = table_columns(conn)
    inserted = 0
    updated = 0
    skipped = 0
    for row in rows:
        if not row["type"] or not row["grade"] or not row["name"] or not row["price"]:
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
            f"INSERT INTO lingshou ({', '.join(names)}) VALUES ({placeholders})",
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
    rows = [map_decoded_to_lingshou(record) for record in records]
    unmapped = collect_unmapped(records)

    print(f"Decoded files: {len(list(args.decoded_dir.glob('*.json')))}")
    print(f"Decoded records: {len(records)}")
    print("Type counts:", dict(Counter(row.get("type") or "未识别类型" for row in rows)))
    print("Grade counts:", dict(Counter(row.get("grade") or "未识别品级" for row in rows)))
    print("Name counts:", dict(Counter(row.get("name") or "未识别名称" for row in rows)))
    print("Mutation color counts:", dict(Counter(mutation_color_label(row) for row in rows)))
    print("Skill counts:", dict(Counter(row.get(f"skill_{index}") for row in rows for index in range(1, 5) if row.get(f"skill_{index}"))))

    with sqlite3.connect(args.db) as conn:
        added_columns = [] if args.dry_run else ensure_lingshou_columns(conn)
        present = sum(1 for row in rows if find_existing_row_id(conn, row) is not None)
        if args.dry_run:
            print("Dry run: database was not modified.")
            missing_columns = [column for column in LINGSHOU_EXTRA_COLUMNS if column not in table_columns(conn)]
            print(f"Missing lingshou columns: {missing_columns or 'none'}")
            print(f"Rows that already look present: {present}")
        else:
            print(f"Added lingshou columns: {', '.join(added_columns) if added_columns else 'none'}")
            inserted, updated, skipped, option_inserted = insert_rows(conn, rows)
            print(f"Inserted rows: {inserted}")
            print(f"Backfilled existing rows: {updated}")
            print(f"Skipped rows: {skipped}")
            print(f"Inserted option items: {option_inserted}")

    print_unmapped(unmapped)


if __name__ == "__main__":
    main()
