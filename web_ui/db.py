import os
from datetime import date, timedelta
from typing import Optional

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/timetracker")


def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def create_entry(target_date: date, description: str, hours: Optional[float] = None) -> dict:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO time_entries (date, description, hours) VALUES (%s, %s, %s) RETURNING id, description, created_at, date, hours",
            (target_date, description, hours),
        )
        conn.commit()
        return cur.fetchone()


def get_entries_by_date(target_date: date) -> list[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT id, description, created_at, date, hours "
            "FROM time_entries WHERE date = %s ORDER BY created_at",
            (target_date,),
        )
        return cur.fetchall()


def get_entries_range(start_date: date, end_date: date) -> list[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT id, description, created_at, date, hours "
            "FROM time_entries WHERE date >= %s AND date <= %s "
            "ORDER BY date, created_at",
            (start_date, end_date),
        )
        return cur.fetchall()


def update_entry_hours(entry_id: int, hours: Optional[float]) -> bool:
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE time_entries SET hours = %s WHERE id = %s",
            (hours, entry_id),
        )
        conn.commit()
        return cur.rowcount > 0


def update_entry_description(entry_id: int, description: str) -> bool:
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE time_entries SET description = %s WHERE id = %s",
            (description, entry_id),
        )
        conn.commit()
        return cur.rowcount > 0


def delete_entry(entry_id: int) -> bool:
    with get_connection() as conn:
        cur = conn.execute(
            "DELETE FROM time_entries WHERE id = %s", (entry_id,),
        )
        conn.commit()
        return cur.rowcount > 0


def get_timesheet(start_date: date, end_date: date) -> list[dict]:
    with get_connection() as conn:
        cur = conn.execute(
            "SELECT date, COALESCE(SUM(hours), 0) as total_hours, "
            "COUNT(*) as entry_count "
            "FROM time_entries WHERE date >= %s AND date <= %s "
            "GROUP BY date ORDER BY date",
            (start_date, end_date),
        )
        return cur.fetchall()
