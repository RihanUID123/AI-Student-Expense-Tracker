
import sqlite3

# Connect to database
def connect_db():
    conn = sqlite3.connect("expenses.db")
    return conn


# Create expenses table
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            payment TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Add expense
def add_expense(description, amount, category, expense_date, payment):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (description, amount, category, expense_date, payment)
        VALUES (?, ?, ?, ?, ?)
    """, (description, amount, category, str(expense_date), payment))

    conn.commit()
    conn.close()


# Get all expenses
def get_expenses():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, description, amount, category, expense_date, payment
        FROM expenses
        ORDER BY expense_date DESC, id DESC
    """)

    data = cursor.fetchall()
    conn.close()

    return data


# Save monthly budget
def save_budget(month, amount):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)

    cursor.execute("""
        INSERT OR REPLACE INTO budgets (month, amount)
        VALUES (?, ?)
    """, (month, amount))

    conn.commit()
    conn.close()



# Get monthly budget
def get_budget(month):
    conn = connect_db()
    cursor = conn.cursor()

    # Create table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            amount REAL NOT NULL
        )
    """)

    cursor.execute(
        "SELECT amount FROM budgets WHERE month = ?",
        (month,)
    )

    result = cursor.fetchone()

    conn.close()

    return result[0] if result else 0

    import sqlite3


# Connect to database
def connect_db():
    conn = sqlite3.connect("expenses.db")
    return conn


# Create expenses table
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            payment TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Insert new expense
def add_expense(description, amount, category, expense_date, payment):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (description, amount, category, expense_date, payment)
        VALUES (?, ?, ?, ?, ?)
    """, (description, amount, category, str(expense_date), payment))

    conn.commit()
    conn.close()


# Retrieve all expenses
def get_expenses():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, description, amount, category, expense_date, payment
        FROM expenses
        ORDER BY expense_date DESC, id DESC
    """)

    data = cursor.fetchall()
    conn.close()
    return data


# Delete one expense by ID
def delete_expense(expense_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id = ?", (int(expense_id),))

    conn.commit()
    conn.close()

