from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from budget import (
    calculate_budget,
    calculate_expenses_by_category,
    calculate_monthly_expenses,
    calculate_period_summary,
)
from database import (
    add_transaction,
    create_database,
    delete_transaction,
    get_monthly_budget,
    get_transactions,
    update_monthly_budget,
    update_transaction,
)

# Konfiguration af siden
st.set_page_config(page_title="Budget Manager", page_icon="💰", layout="wide")


def load_css():
    css_path = Path(__file__).resolve().parent / "style.css"

    with open(css_path, encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True,
        )


load_css()


# Formater beløb efter dansk standard
def format_kr(amount):
    formatted = f"{amount:,.2f}"
    formatted = formatted.replace(",", "X")
    formatted = formatted.replace(".", ",")
    formatted = formatted.replace("X", ".")
    return formatted + " kr."


# Opret database
create_database()


def show_flash_message():
    """Vis en gemt succesbesked én gang efter en Streamlit-rerun."""
    if "flash_message" in st.session_state:
        message = st.session_state.pop("flash_message")
        st.success(message)


show_flash_message()


# Titel
st.title("💰 Budget Manager")
st.write("Velkommen til din personlige budgetmanager!")

# Navigation i venstre side
st.sidebar.title("💰 Budget Manager")
st.sidebar.caption("DIN PERSONLIGE ØKONOMI")

menu = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "➕ Tilføj transaktion",
        "📋 Transaktionshistorik",
        "⚙️ Budgetindstillinger",
    ],
    label_visibility="collapsed",
)

# Fjern ikonerne fra det valgte menupunkt
menu = menu.split(" ", 1)[1]

# Vis valgt side


if menu == "Dashboard":
    st.header("Økonomisk overblik")

    transactions = get_transactions()

    income, expenses, balance = calculate_budget(transactions)

    monthly_budget = get_monthly_budget()
    monthly_expenses = calculate_monthly_expenses(transactions)

    remaining_budget = monthly_budget - monthly_expenses

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        st.metric(label="💰 Indtægter", value=format_kr(income))

    with col2:
        st.metric(label="💸 Udgifter", value=format_kr(expenses))

    with col3:
        st.metric(label="📊 Saldo", value=format_kr(balance))

    st.divider()

    st.subheader("Månedligt budget")

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        st.metric("🎯 Budget", format_kr(monthly_budget))

    with col2:
        st.metric("💸 Brugt", format_kr(monthly_expenses))

    with col3:
        st.metric("💰 Tilbage", format_kr(remaining_budget))

    if monthly_budget > 0:
        progress = monthly_expenses / monthly_budget

        st.progress(min(progress, 1.0))

        st.write(f"Tilbageværende budget: {format_kr(remaining_budget)}")

        st.write(f"Du har brugt {progress * 100:.1f}% af dit budget.")
    else:
        st.info("Du skal først indstille dit månedlige budget.")

    st.divider()

    st.write(f"Antal transaktioner: {len(transactions)}")

    # Månedlig og årlig økonomi
    st.divider()

    st.subheader("Månedlig og årlig økonomi")

    current_year = date.today().year

    years = sorted(
        set([current_year] + [int(t[5][:4]) for t in transactions]), reverse=True
    )

    months = {
        "Januar": 1,
        "Februar": 2,
        "Marts": 3,
        "April": 4,
        "Maj": 5,
        "Juni": 6,
        "Juli": 7,
        "August": 8,
        "September": 9,
        "Oktober": 10,
        "November": 11,
        "December": 12,
    }

    selected_year = st.selectbox("Vælg år", years)

    period_type = st.selectbox("Vælg periode", ["Måned", "Hele året"])

    if period_type == "Måned":
        selected_month = st.selectbox("Vælg måned", list(months.keys()))

        month_number = months[selected_month]

    else:
        month_number = None

    period_income, period_expenses, period_balance = calculate_period_summary(
        transactions, selected_year, month_number
    )

    st.subheader(f"Økonomisk oversigt – {selected_year}")

    if month_number:
        st.write(f"Periode: {selected_month} {selected_year}")
    else:
        st.write(f"Periode: Hele året {selected_year}")

    col1, col2, col3 = st.columns(3)

    col1.metric("Indtægter", format_kr(period_income))
    col2.metric("Udgifter", format_kr(period_expenses))
    col3.metric("Saldo", format_kr(period_balance))

    # Graf over hele året
    if period_type == "Hele året":
        st.divider()

        st.subheader("Årets økonomiske udvikling")

        chart_data = []

        for month_name, month_number in months.items():
            month_income, month_expenses, month_balance = calculate_period_summary(
                transactions, selected_year, month_number
            )

            chart_data.append(
                {
                    "Måned": month_name,
                    "Type": "Indtægter",
                    "Beløb": month_income,
                    "Visning": format_kr(month_income),
                }
            )

            chart_data.append(
                {
                    "Måned": month_name,
                    "Type": "Udgifter",
                    "Beløb": month_expenses,
                    "Visning": format_kr(month_expenses),
                }
            )

        fig = px.bar(
            chart_data,
            x="Måned",
            y="Beløb",
            color="Type",
            barmode="group",
            title="Indtægter og udgifter pr. måned",
            hover_data=["Visning"],
            category_orders={"Måned": list(months.keys())},
        )

        st.plotly_chart(fig, use_container_width=True)

    # Udgifter fordelt på kategorier
    st.divider()

    st.subheader("Udgifter fordelt på kategorier")

    expenses_by_category = calculate_expenses_by_category(
        transactions, selected_year, month_number if period_type == "Måned" else None
    )

    if expenses_by_category:
        fig = px.pie(
            names=list(expenses_by_category.keys()),
            values=list(expenses_by_category.values()),
            title="Fordeling af udgifter",
            hole=0.35,
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate="%{label}: %{value:,.2f} kr.<extra></extra>",
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Der er endnu ingen udgifter at vise.")


elif menu == "Tilføj transaktion":
    st.header("Tilføj transaktion")

    with st.form("transaction_form"):
        transaction_type = st.selectbox("Type", ["Indtægt", "Udgift"])

        description = st.text_input("Beskrivelse")

        amount = st.number_input("Beløb (kr.)", min_value=0.01, step=100.0)

        category = st.selectbox(
            "Kategori",
            [
                "Bolig",
                "Mad og dagligvarer",
                "Transport",
                "Underholdning",
                "Shopping",
                "Løn",
                "SU",
                "Andet",
            ],
        )

        date = st.date_input("Dato")

        submitted = st.form_submit_button("Gem transaktion")

        if submitted:
            if description.strip():
                add_transaction(
                    description,
                    amount,
                    category,
                    transaction_type,
                    date.strftime("%Y-%m-%d"),
                )

                st.session_state["flash_message"] = "Transaktionen er gemt!"
                st.rerun()
            else:
                st.error("Du skal indtaste en beskrivelse.")


elif menu == "Transaktionshistorik":
    st.header("Transaktionshistorik")

    transactions = get_transactions()

    if transactions:
        transaction_data = [
            {
                "ID": t[0],
                "Beskrivelse": t[1],
                "Beløb (kr.)": t[2],
                "Kategori": t[3],
                "Type": t[4],
                "Dato": t[5],
            }
            for t in transactions
        ]

        df = pd.DataFrame(transaction_data)
        df["Beløb (kr.)"] = df["Beløb (kr.)"].map(
            lambda amount: (
                f"{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                + " kr."
            )
        )

        def highlight_transaction(row):
            styles = [""] * len(row)

            if row["Type"] == "Indtægt":
                styles[row.index.get_loc("Beløb (kr.)")] = (
                    "color: #15803d; background-color: #ecfdf5; font-weight: bold;"
                )
                styles[row.index.get_loc("Type")] = (
                    "color: #15803d; background-color: #ecfdf5; font-weight: bold;"
                )

            elif row["Type"] == "Udgift":
                styles[row.index.get_loc("Beløb (kr.)")] = (
                    "color: #dc2626; background-color: #fef2f2; font-weight: bold;"
                )
                styles[row.index.get_loc("Type")] = (
                    "color: #dc2626; background-color: #fef2f2; font-weight: bold;"
                )

            return styles

        styled_df = df.style.apply(highlight_transaction, axis=1)
        st.dataframe(styled_df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Redigér eller slet transaktion")

        transaction_ids = [t[0] for t in transactions]
        selected_id = st.selectbox("Vælg transaktion", transaction_ids)
        selected_transaction = next(
            t for t in transactions if t[0] == selected_id
        )

        with st.form("edit_transaction"):
            description = st.text_input(
                "Beskrivelse", value=selected_transaction[1]
            )

            amount = st.number_input(
                "Beløb (kr.)",
                min_value=0.01,
                value=float(selected_transaction[2]),
            )

            category = st.text_input(
                "Kategori", value=selected_transaction[3]
            )

            transaction_type = st.selectbox(
                "Type",
                ["Indtægt", "Udgift"],
                index=["Indtægt", "Udgift"].index(selected_transaction[4]),
            )

            date = st.text_input(
                "Dato (YYYY-MM-DD)", value=selected_transaction[5]
            )

            update_button = st.form_submit_button("Gem ændringer")

        if update_button:
            if not description.strip():
                st.error("Beskrivelsen må ikke være tom.")

            elif amount <= 0:
                st.error("Beløbet skal være større end 0.")

            elif not category.strip():
                st.error("Du skal vælge en kategori.")

            else:
                from datetime import datetime

                try:
                    datetime.strptime(date, "%Y-%m-%d")

                    update_transaction(
                        selected_id,
                        description,
                        amount,
                        category,
                        transaction_type,
                        date,
                    )

                    st.session_state["flash_message"] = "Transaktionen er opdateret!"
                    st.rerun()

                except ValueError:
                    st.error("Datoen skal have formatet YYYY-MM-DD.")

        if "confirm_delete" not in st.session_state:
            st.session_state.confirm_delete = False

        if st.button("Slet transaktion", type="secondary"):
            st.session_state.confirm_delete = True

        if st.session_state.confirm_delete:
            st.warning("Er du sikker på, at du vil slette denne transaktion?")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Ja, slet transaktionen", type="primary"):
                    delete_transaction(selected_id)
                    st.session_state.confirm_delete = False
                    st.session_state["flash_message"] = "Transaktionen er slettet!"
                    st.rerun()

            with col2:
                if st.button("Annuller"):
                    st.session_state.confirm_delete = False
                    st.rerun()

    else:
        st.info("Du har endnu ingen transaktioner.")


elif menu == "Budgetindstillinger":
    st.header("Budgetindstillinger")

    current_budget = get_monthly_budget()

    with st.form("budget_form"):
        monthly_budget = st.number_input(
            "Dit månedlige budget (kr.)",
            min_value=0.0,
            value=float(current_budget),
            step=500.0,
        )

        submitted = st.form_submit_button("Gem budget")

        if submitted:
            update_monthly_budget(monthly_budget)
            st.session_state["flash_message"] = "Dit budget er blevet gemt!"
            st.rerun()
