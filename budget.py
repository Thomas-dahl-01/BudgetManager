from datetime import date


def calculate_budget(transactions):
    total_income = 0
    total_expenses = 0

    for transaction in transactions:
        amount = transaction[2]
        transaction_type = transaction[4]

        if transaction_type == "Indtægt":
            total_income += amount
        elif transaction_type == "Udgift":
            total_expenses += amount

    balance = total_income - total_expenses

    return total_income, total_expenses, balance


def calculate_monthly_expenses(transactions):
    current_month = date.today().strftime("%Y-%m")
    monthly_expenses = 0

    for transaction in transactions:
        transaction_date = transaction[5]
        transaction_type = transaction[4]
        amount = transaction[2]

        if transaction_type == "Udgift" and transaction_date.startswith(current_month):
            monthly_expenses += amount

    return monthly_expenses


def calculate_expenses_by_category(transactions, year=None, month=None):
    expenses = {}

    if month:
        selected_period = f"{year}-{month:02d}"
    elif year:
        selected_period = str(year)
    else:
        selected_period = None

    for transaction in transactions:
        category = transaction[3]
        amount = transaction[2]
        transaction_type = transaction[4]
        transaction_date = transaction[5]

        if transaction_type != "Udgift":
            continue

        if selected_period and not transaction_date.startswith(selected_period):
            continue

        if category in expenses:
            expenses[category] += amount
        else:
            expenses[category] = amount

    return expenses


def calculate_period_summary(transactions, year, month=None):
    total_income = 0
    total_expenses = 0

    if month:
        selected_period = f"{year}-{month:02d}"
    else:
        selected_period = str(year)

    for transaction in transactions:
        transaction_date = transaction[5]
        transaction_type = transaction[4]
        amount = transaction[2]

        if transaction_date.startswith(selected_period):
            if transaction_type == "Indtægt":
                total_income += amount
            elif transaction_type == "Udgift":
                total_expenses += amount

    balance = total_income - total_expenses

    return total_income, total_expenses, balance
