
import streamlit as st
import pandas as pd
import database

# Page settings
st.set_page_config(
    page_title="AI Student Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database table
database.create_table()

st.title("💰 AI Student Expense Tracker")
st.write("Manage your income and daily expenses.")

# Sidebar navigation
st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Choose a page",
    ["Dashboard", "Add Expense", "View Expenses", "Budget"]
)


# Load expenses from database
def load_expenses():
    records = database.get_expenses()

    df = pd.DataFrame(
        records,
        columns=[
            "ID",
            "Description",
            "Amount",
            "Category",
            "Date",
            "Payment"
        ]
    )

    return df


# Dashboard
if menu == "Dashboard":

    st.header("📊 My Dashboard")

    df = load_expenses()

    total_expenses = df["Amount"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Income", "₹0")

    col2.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col3.metric("Remaining Balance", "₹0")

    st.subheader("Recent Expenses")

    if not df.empty:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No expenses added yet.")


# Add Expense
elif menu == "Add Expense":

    st.header("➕ Add New Expense")

    with st.form("expense_form"):

        description = st.text_input("Expense Description")

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=10.0
        )

        category = st.selectbox(
            "Category",
            [
                "Food",
                "Transport",
                "Shopping",
                "Education",
                "Entertainment",
                "Other"
            ]
        )

        expense_date = st.date_input("Expense Date")

        payment = st.selectbox(
            "Payment Method",
            ["Cash", "UPI", "Debit Card", "Credit Card"]
        )

        submit = st.form_submit_button("Save Expense")

        if submit:

            if description.strip() == "":
                st.error("Please enter a description.")

            elif amount <= 0:
                st.error("Amount must be greater than zero.")

            else:

                database.add_expense(
                    description,
                    amount,
                    category,
                    expense_date,
                    payment
                )

                st.success("Expense saved successfully! 🎉")


# View Expenses
elif menu == "View Expenses":

    st.header("📋 All Expenses")

    df = load_expenses()

    if not df.empty:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.write(
            f"Total Expenses: ₹{df['Amount'].sum():,.2f}"
        )

    else:
        st.info("No expenses found.")



elif menu == "Budget":

    st.header("🎯 Monthly Budget")

    current_month = pd.Timestamp.today().strftime("%Y-%m")

    budget = database.get_budget(current_month)

    st.subheader("Set Your Monthly Budget")

    new_budget = st.number_input(
        "Enter your monthly budget (₹)",
        min_value=0.0,
        value=float(budget),
        step=500.0
    )

    if st.button("Save Budget"):

        if new_budget > 0:
            database.save_budget(current_month, new_budget)
            st.success("Monthly budget saved successfully!")
            st.rerun()
        else:
            st.error("Please enter a budget greater than zero.")

    df = load_expenses()

    if not df.empty:
        monthly_expenses = df[
            df["Date"].str.startswith(current_month)
        ]["Amount"].sum()
    else:
        monthly_expenses = 0

    remaining = budget - monthly_expenses

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"₹{budget:,.2f}")
    col2.metric("Spent", f"₹{monthly_expenses:,.2f}")
    col3.metric("Remaining", f"₹{remaining:,.2f}")

    if budget > 0:
        progress = min(monthly_expenses / budget, 1.0)
        st.progress(progress)

        if monthly_expenses > budget:
            st.warning("You have exceeded your monthly budget!")
        else:
            st.success("You are within your monthly budget.")
    else:
        st.info("Set your monthly budget to get started.")

