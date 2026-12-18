import sqlite3
from contextlib import closing
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "budget.db"


def create_database():
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                date TEXT NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS budget_settings (
                id INTEGER PRIMARY KEY,
                monthly_budget REAL NOT NULL
            )
            """
        )


def add_transaction(description, amount, category, transaction_type, date):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO transactions
            (description, amount, category, transaction_type, date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (description, amount, category, transaction_type, date),
        )


def get_transactions():
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM transactions ORDER BY date DESC")
        transactions = cursor.fetchall()

    return transactions


def update_transaction(
    transaction_id, description, amount, category, transaction_type, date
):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE transactions
            SET description = ?,
                amount = ?,
                category = ?,
                transaction_type = ?,
                date = ?
            WHERE id = ?
            """,
            (description, amount, category, transaction_type, date, transaction_id),
        )


def delete_transaction(transaction_id):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))


def get_monthly_budget():
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute("SELECT monthly_budget FROM budget_settings WHERE id = 1")
        result = cursor.fetchone()

    if result:
        return result[0]

    return 0


def update_monthly_budget(amount):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO budget_settings (id, monthly_budget)
            VALUES (1, ?)
            ON CONFLICT(id)
            DO UPDATE SET monthly_budget = excluded.monthly_budget
            """,
            (amount,),
        )
