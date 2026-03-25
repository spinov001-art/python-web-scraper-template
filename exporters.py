"""Data exporters: CSV, JSON, SQLite, PostgreSQL."""

import csv
import json
import logging
import sqlite3
from typing import Any

logger = logging.getLogger(__name__)


class CSVExporter:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def export(self, data: list[dict]):
        if not data:
            return
        with open(self.filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        logger.info(f"Exported {len(data)} rows to {self.filepath}")


class JSONExporter:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def export(self, data: list[dict]):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info(f"Exported {len(data)} items to {self.filepath}")


class SQLiteExporter:
    def __init__(self, db_path: str, table_name: str = "scraped_data"):
        self.db_path = db_path
        self.table_name = table_name

    def export(self, data: list[dict]):
        if not data:
            return
        conn = sqlite3.connect(self.db_path)
        columns = data[0].keys()
        col_defs = ", ".join(f'"{c}" TEXT' for c in columns)
        conn.execute(f'CREATE TABLE IF NOT EXISTS "{self.table_name}" ({col_defs})')
        placeholders = ", ".join("?" for _ in columns)
        col_names = ", ".join(f'"{c}"' for c in columns)
        for row in data:
            values = [str(row.get(c, "")) for c in columns]
            conn.execute(
                f'INSERT INTO "{self.table_name}" ({col_names}) VALUES ({placeholders})',
                values,
            )
        conn.commit()
        conn.close()
        logger.info(f"Exported {len(data)} rows to SQLite: {self.db_path}")


class PostgresExporter:
    def __init__(self, connection_string: str, table_name: str = "scraped_data"):
        self.connection_string = connection_string
        self.table_name = table_name

    def export(self, data: list[dict]):
        try:
            import psycopg2
        except ImportError:
            logger.error("Install psycopg2: pip install psycopg2-binary")
            return

        if not data:
            return

        conn = psycopg2.connect(self.connection_string)
        cur = conn.cursor()
        columns = list(data[0].keys())
        col_defs = ", ".join(f'"{c}" TEXT' for c in columns)
        cur.execute(f'CREATE TABLE IF NOT EXISTS "{self.table_name}" ({col_defs})')
        placeholders = ", ".join("%s" for _ in columns)
        col_names = ", ".join(f'"{c}"' for c in columns)
        for row in data:
            values = [str(row.get(c, "")) for c in columns]
            cur.execute(
                f'INSERT INTO "{self.table_name}" ({col_names}) VALUES ({placeholders})',
                values,
            )
        conn.commit()
        cur.close()
        conn.close()
        logger.info(f"Exported {len(data)} rows to PostgreSQL: {self.table_name}")
