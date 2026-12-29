"""SQLite persistence layer for electricity billing records."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "electricity.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS billing_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                previous_reading REAL NOT NULL,
                current_reading REAL NOT NULL,
                units_consumed REAL NOT NULL,
                bill_amount REAL NOT NULL,
                category TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_billing_customer_id
            ON billing_records(customer_id)
        """)


def add_record(record: dict):
    """Insert one bill record and return its database row ID."""
    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO billing_records (
                customer_id, customer_name, previous_reading,
                current_reading, units_consumed, bill_amount, category
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            record["id"],
            record["name"],
            record["prev_unit"],
            record["curr_unit"],
            record["used_units"],
            record["bill"],
            record["category"],
        ))
        return cursor.lastrowid


def get_all_records():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                id AS 'Record ID',
                customer_id AS 'Customer ID',
                customer_name AS 'Customer Name',
                previous_reading AS 'Previous Reading',
                current_reading AS 'Current Reading',
                units_consumed AS 'Units Consumed',
                bill_amount AS 'Bill (Rs.)',
                category AS 'Category',
                created_at AS 'Created At'
            FROM billing_records
            ORDER BY id DESC
        """).fetchall()
        return [dict(row) for row in rows]


def search_records(search_term: str):
    """Search by customer ID or customer name."""
    term = f"%{search_term.strip()}%"
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                id AS 'Record ID',
                customer_id AS 'Customer ID',
                customer_name AS 'Customer Name',
                previous_reading AS 'Previous Reading',
                current_reading AS 'Current Reading',
                units_consumed AS 'Units Consumed',
                bill_amount AS 'Bill (Rs.)',
                category AS 'Category',
                created_at AS 'Created At'
            FROM billing_records
            WHERE customer_id LIKE ? OR customer_name LIKE ?
            ORDER BY id DESC
        """, (term, term)).fetchall()
        return [dict(row) for row in rows]

# def delete_record(record_id):
#     with get_connection() as connection:
#         cursor = connection.execute(
#             "DELETE FROM billing_records WHERE id = ?",
#             (record_id,)
#         )
#         return cursor.rowcount > 0
def delete_record_by_customer_id(customer_id):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM billing_records WHERE customer_id = ?",
            (customer_id,)
        )
        return cursor.rowcount