
import streamlit as st
import pandas as pd
import database

# --------------------------------
# PAGE SETTINGS
# --------------------------------
st.set_page_config(
    page_title="AI Student Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# --------------------------------
# CUSTOM DESIGN
# --------------------------------
st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #f4f7fb !important;
}

/* Main page text */
[data-testid="stMain"] {
    color: #202938 !important;
}

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] p,
[data-testid="stMain"] label {
    color: #202938 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #ffffff !important;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}

[data-testid="stMetric"] label,
[data-testid="stMetricValue"] {
    color: #172554 !important;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background-color: #ffffff !important;
    color: #172554 !important;
}

/* Select boxes */
[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #172554 !important;
}

[data-baseweb="select"] input {
    color: #172554 !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background-color: #2563eb !important;
    color: #ffffff !important;
    border-radius: 8px;
    border: none;
}

/* Sidebar background */
section[data-testid="stSidebar"] {
    background-color: #172554 !important;
}

/* Sidebar text */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] span {
    color: #ffffff !important;
}

/* Sidebar dropdown */
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #ffffff !important;
}

section[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #172554 !important;
}

/* Dropdown popup */
[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background-color: #ffffff !important;
}

[role="option"],
[role="listbox"] * {
    color: #172554 !important;
}

/* Data tables */
[data-testid="stDataFrame"] {
    background-color: #ffffff !important;
}

/* Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# DATABASE
# --------------------------------
database.create_table()


# --------------------------------
# LOAD EXPENSES
# --------------------------------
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


df = load_expenses()

current_month = pd.Timestamp.today().strftime("%Y-%m")

if not df.empty:

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    monthly_df = df[
        df["Date"].dt.strftime("%Y-%m") == current_month
    ]

    total_expenses = df["Amount"].sum()
    monthly_expenses = monthly_df["Amount"].sum()

else:

    monthly_df = df.copy()
    total_expenses = 0
    monthly_expenses = 0


# --------------------------------
# SIDEBAR
# --------------------------------
st.sidebar.markdown("# 💰 Expense Tracker")
st.sidebar.caption("PERSONAL FINANCE MANAGER")

st.sidebar.divider()

menu = st.sidebar.selectbox(
    "NAVIGATION",
    [
        "Dashboard",
        "Add Expense",
        "View Expenses",
        "Budget"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Manage your money wisely.")
st.sidebar.markdown("Built with Python and Streamlit")


# --------------------------------
# DASHBOARD
# --------------------------------
if menu == "Dashboard":

    st.title("📊 Dashboard")

    st.write(
        "Welcome back! Here's your financial overview."
    )

    st.divider()

    budget = database.get_budget(current_month)

    remaining = budget - monthly_expenses

    # Summary cards
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col2.metric(
        "This Month",
        f"₹{monthly_expenses:,.2f}"
    )

    col3.metric(
        "Remaining Budget",
        f"₹{remaining:,.2f}" if budget > 0 else "Not set"
    )

    st.write("")

    # Charts
    st.subheader("📈 Expense Analytics")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:

        st.markdown("**Category-wise Spending**")

        if not df.empty:

            category_data = (
                df.groupby("Category")["Amount"]
                .sum()
                .sort_values(ascending=False)
            )

            st.bar_chart(category_data)

        else:

            st.info("Add expenses to see your chart.")

    with chart_col2:

        st.markdown("**Monthly Spending**")

        if not df.empty:

            monthly_data = df.copy()

            monthly_data["Month"] = (
                monthly_data["Date"].dt.strftime("%Y-%m")
            )

            monthly_data = (
                monthly_data.groupby("Month")["Amount"]
                .sum()
                .sort_index()
            )

            st.bar_chart(monthly_data)

        else:

            st.info("No monthly data available yet.")

    # Recent expenses
    st.divider()

    st.subheader("🧾 Recent Transactions")

    if not df.empty:

        recent = df.sort_values(
            "Date",
            ascending=False
        ).head(5).copy()

        recent["Date"] = recent["Date"].dt.strftime(
            "%d %b %Y"
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount": st.column_config.NumberColumn(
                    "Amount (₹)",
                    format="₹%.2f"
                )
            }
        )

    else:

        st.info(
            "No expenses added yet. Start by adding your first expense!"
        )


# --------------------------------
# ADD EXPENSE
# --------------------------------
elif menu == "Add Expense":

    st.title("➕ Add New Expense")

    st.write("Record your daily spending below.")

    st.divider()

    with st.container(border=True):

        with st.form("expense_form"):

            st.subheader("Expense Details")

            description = st.text_input(
                "Expense Description",
                placeholder="Example: Lunch, Bus ticket, Books"
            )

            col1, col2 = st.columns(2)

            with col1:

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

            with col2:

                expense_date = st.date_input("Expense Date")

                payment = st.selectbox(
                    "Payment Method",
                    [
                        "Cash",
                        "UPI",
                        "Debit Card",
                        "Credit Card"
                    ]
                )

            submit = st.form_submit_button(
                "💾 Save Expense",
                use_container_width=True
            )

            if submit:

                if description.strip() == "":

                    st.error("Please enter a description.")

                elif amount <= 0:

                    st.error(
                        "Amount must be greater than zero."
                    )

                else:

                    database.add_expense(
                        description,
                        amount,
                        category,
                        expense_date,
                        payment
                    )

                    st.success(
                        "Expense saved successfully! 🎉"
                    )


# --------------------------------
# VIEW EXPENSES
# --------------------------------
elif menu == "View Expenses":

    st.title("📋 All Transactions")

    st.write("View your complete expense history.")

    st.divider()

    if not df.empty:

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Transactions",
            len(df)
        )

        col2.metric(
            "Total Amount",
            f"₹{total_expenses:,.2f}"
        )

        st.write("")

        search = st.text_input(
            "🔍 Search expenses",
            placeholder="Search by description or category"
        )

        filtered_df = df.copy()

        if search:

            filtered_df = filtered_df[
                filtered_df["Description"].str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered_df["Category"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        display_df = filtered_df.copy()

        display_df["Date"] = display_df["Date"].dt.strftime(
            "%d %b %Y"
        )

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount": st.column_config.NumberColumn(
                    "Amount (₹)",
                    format="₹%.2f"
                )
            }
        )

    else:

        st.info(
            "No expenses found. Add your first expense!"
        )


# --------------------------------
# MONTHLY BUDGET
# --------------------------------
elif menu == "Budget":

    st.title("🎯 Monthly Budget")

    st.write(
        "Plan your spending and stay within your budget."
    )

    st.divider()

    budget = database.get_budget(current_month)

    with st.container(border=True):

        st.subheader("Set Your Monthly Budget")

        new_budget = st.number_input(
            "Enter your monthly budget (₹)",
            min_value=0.0,
            value=float(budget),
            step=500.0
        )

        if st.button("💾 Save Budget"):

            if new_budget > 0:

                database.save_budget(
                    current_month,
                    new_budget
                )

                st.success(
                    "Monthly budget saved successfully!"
                )

                st.rerun()

            else:

                st.error(
                    "Please enter a budget greater than zero."
                )

    st.write("")

    remaining = budget - monthly_expenses

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Budget",
        f"₹{budget:,.2f}"
    )

    col2.metric(
        "Amount Spent",
        f"₹{monthly_expenses:,.2f}"
    )

    col3.metric(
        "Remaining",
        f"₹{remaining:,.2f}"
    )

    st.divider()

    st.subheader("Budget Usage")

    if budget > 0:

        progress = min(
            monthly_expenses / budget,
            1.0
        )

        st.progress(progress)

        st.write(
            f"You have used {progress * 100:.1f}% "
            "of your monthly budget."
        )

        if monthly_expenses > budget:

            st.error(
                "⚠️ You have exceeded your monthly budget!"
            )

        else:

            st.success(
                "✅ You are within your monthly budget."
            )

    else:

        st.info(
            "Set your monthly budget to start tracking your spending."
        )

import calendar
from datetime import date
import pandas as pd
import streamlit as st
import database

st.set_page_config(
    page_title="AI Student Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database table
database.create_table()

st.title("💰 AI Student Expense Tracker")
st.write("Manage your income and daily expenses.")

# Navigation
st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Choose a page",
    ["Dashboard", "Add Expense", "View Expenses", "Budget", "AI Insights"]
)


# Retrieve database records
def load_expenses():
    records = database.get_expenses()

    df = pd.DataFrame(
        records,
        columns=[
            "ID", "Description", "Amount",
            "Category", "Date", "Payment"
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
                "Food", "Transport", "Shopping",
                "Education", "Entertainment", "Other"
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
                st.success("Expense saved permanently! ✅")


# View Expenses
elif menu == "View Expenses":
    st.header("📋 All Expenses")

    df = load_expenses()

    if not df.empty:
        filter_col1, filter_col2 = st.columns(2)

        categories = ["All"] + sorted(df["Category"].unique().tolist())
        selected_category = filter_col1.selectbox(
            "Filter by Category",
            categories
        )

        search_text = filter_col2.text_input(
            "Search Description",
            placeholder="Type a keyword (e.g., lunch, bus, book)"
        )

        filtered_df = df.copy()

        if selected_category != "All":
            filtered_df = filtered_df[
                filtered_df["Category"] == selected_category
            ]

        if search_text.strip() != "":
            filtered_df = filtered_df[
                filtered_df["Description"].str.contains(
                    search_text.strip(),
                    case=False,
                    na=False
                )
            ]

        if not filtered_df.empty:
            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

            st.write(
                "Total Expenses:",
                f"₹{filtered_df['Amount'].sum():,.2f}"
            )

            st.subheader("🗑️ Delete an Expense")
            delete_col1, delete_col2 = st.columns(2)

            expense_ids = filtered_df["ID"].tolist()
            selected_id = delete_col1.selectbox(
                "Select Expense ID to Delete",
                expense_ids
            )

            confirm_delete = delete_col2.checkbox(
                f"Confirm deleting ID {selected_id}"
            )

            if st.button("Delete Selected Expense"):
                if not confirm_delete:
                    st.warning("Please tick the confirmation box first.")
                else:
                    database.delete_expense(selected_id)
                    st.success(f"Expense ID {selected_id} deleted.")
                    st.rerun()
        else:
            st.info("No expenses match your filter.")
    else:
        st.info("No expenses found.")


# Budget
elif menu == "Budget":
    st.header("🎯 Monthly Budget")
    st.info("We will build budget management next.")


# AI Insights
elif menu == "AI Insights":
    st.header("🤖 AI Spending Insights")

    df = load_expenses()

    if df.empty:
        st.info("Add a few expenses first to see spending insights.")
    else:
        df["ParsedDate"] = pd.to_datetime(df["Date"], errors="coerce")
        today = date.today()

        current_month_df = df[
            (df["ParsedDate"].dt.year == today.year)
            & (df["ParsedDate"].dt.month == today.month)
        ]

        if current_month_df.empty:
            st.info(
                "No expenses recorded for this month yet. "
                "Showing insights across all saved expenses instead."
            )
            analysis_df = df
            days_elapsed = max(analysis_df["ParsedDate"].dt.date.nunique(), 1)
        else:
            analysis_df = current_month_df
            days_elapsed = max(today.day, 1)

        total_spent = analysis_df["Amount"].sum()
        daily_average = total_spent / days_elapsed
        days_in_month = calendar.monthrange(today.year, today.month)[1]
        projected_month_total = daily_average * days_in_month

        category_totals = (
            analysis_df.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )
        top_category = category_totals.index[0]
        top_category_amount = category_totals.iloc[0]
        top_category_share = (top_category_amount / total_spent) * 100

        m1, m2, m3 = st.columns(3)
        m1.metric("Daily Average Spend", f"₹{daily_average:,.2f}")
        m2.metric("Projected Month Total", f"₹{projected_month_total:,.2f}")
        m3.metric("Top Category", top_category)

        st.subheader("Smart Summary")
        st.write(
            f"**{top_category}** is your highest spending category at "
            f"**₹{top_category_amount:,.2f}** "
            f"(**{top_category_share:.1f}%** of analyzed spending)."
        )
        st.write(
            f"At your current pace of **₹{daily_average:,.2f}/day**, your "
            f"estimated total for this {days_in_month}-day month is "
            f"**₹{projected_month_total:,.2f}**."
        )

        if top_category_share >= 40:
            st.warning(
                f"{top_category} takes up 40% or more of your spending. "
                "Trimming a few purchases here will lower your monthly total fastest."
            )
        else:
            st.success(
                "Your spending is fairly spread out across categories."
            )

        st.subheader("Spending by Category")
        st.bar_chart(category_totals)
