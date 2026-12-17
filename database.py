import sqlite3


def create_database():
    connection = sqlite3.connect("budget.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            transaction_type TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budget_settings (
            id INTEGER PRIMARY KEY,
            monthly_budget REAL NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def add_transaction(description, amount, category, transaction_type, date):
    connection = sqlite3.connect("budget.db")
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO transactions
        (description, amount, category, transaction_type, date)
        VALUES (?, ?, ?, ?, ?)
    """,
        (description, amount, category, transaction_type, date),
    )

    connection.commit()
    connection.close()


def get_transactions():
    connection = sqlite3.connect("budget.db")

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM transactions ORDER BY date DESC")

    transactions = cursor.fetchall()

    connection.close()

    return transactions


def update_transaction(
    transaction_id, description, amount, category, transaction_type, date
):
    connection = sqlite3.connect("budget.db")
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

    connection.commit()
    connection.close()


def delete_transaction(transaction_id):
    connection = sqlite3.connect("budget.db")
    cursor = connection.cursor()

    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))

    connection.commit()
    connection.close()


def get_monthly_budget():
    connection = sqlite3.connect("budget.db")
    cursor = connection.cursor()

    cursor.execute("SELECT monthly_budget FROM budget_settings WHERE id = 1")

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[0]

    return 0


def update_monthly_budget(amount):
    connection = sqlite3.connect("budget.db")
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

    connection.commit()
    connection.close()
