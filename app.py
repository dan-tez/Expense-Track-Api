from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

app = Flask(__name__)

# -------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------
def db_connection():
    """
    Establish and return a PostgreSQL database connection.
    Returns None if connection fails.
    """
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS")
        )
        return conn
    except psycopg2.Error as e:
        print("Database connection error:", e)
        return None


# -------------------------------------------------
# EXPENSES ENDPOINT (GET, POST)
# -------------------------------------------------
@app.route("/api/expenses/<int:user_id>", methods=["GET", "POST"])
def expenses(user_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # -------------------------------
    # GET all expenses for a user
    # -------------------------------
    if request.method == "GET":
        try:
            cursor.execute("SELECT * FROM expenses WHERE user_id = %s;", (user_id,))
            expenses = cursor.fetchall()
        except Exception as e:
            conn.close()
            return jsonify({"error": str(e)}), 500
        conn.close()

        # ✅ Return 200 with empty list instead of 404
        return jsonify(expenses or []), 200

    # -------------------------------
    # POST a new expense
    # -------------------------------
    if request.method == "POST":
        data = request.get_json()
        required_fields = ["amount", "details", "expense_date", "name"]
        missing = [f for f in required_fields if f not in data or not data[f]]

        # Validate required fields
        if missing:
            return jsonify({
                "error": "Missing one or more required fields",
                "missing_fields": missing
            }), 400

        try:
            sql = """
                INSERT INTO expenses (amount, details, expense_date, name, budget_id, category_id, user_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id;
            """
            cursor.execute(sql, (
                data.get("amount"),
                data.get("details"),
                data.get("expense_date"),
                data.get("name"),
                data.get("budget_id"),
                data.get("category_id"),
                user_id
            ))
            expense_id = cursor.fetchone()["id"]
            conn.commit()
            conn.close()
            return jsonify({"message": f"Expense {expense_id} created for user {user_id}"}), 201
        except Exception as e:
            conn.close()
            return jsonify({"error": str(e)}), 500


# -------------------------------------------------
# SINGLE EXPENSE ENDPOINT (PUT, DELETE)
# -------------------------------------------------
@app.route("/api/expense/<int:expense_id>", methods=["PUT", "DELETE"])
def single_expense(expense_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # -------------------------------
    # UPDATE existing expense
    # -------------------------------
    if request.method == "PUT":
        data = request.get_json()
        required_fields = ["amount", "details", "expense_date", "name"]
        missing = [f for f in required_fields if f not in data or not data[f]]

        if missing:
            return jsonify({
                "error": "Missing one or more required fields",
                "missing_fields": missing
            }), 400

        try:
            sql = """
                UPDATE expenses
                SET amount = %s, details = %s, expense_date = %s, name = %s
                WHERE id = %s
            """
            cursor.execute(sql, (
                data.get("amount"),
                data.get("details"),
                data.get("expense_date"),
                data.get("name"),
                expense_id
            ))
            conn.commit()
            conn.close()
            return jsonify({"message": f"Expense {expense_id} updated successfully"}), 200
        except Exception as e:
            conn.close()
            return jsonify({"error": str(e)}), 500

    # -------------------------------
    # DELETE existing expense
    # -------------------------------
    if request.method == "DELETE":
        try:
            cursor.execute("DELETE FROM expenses WHERE id = %s;", (expense_id,))
            conn.commit()
            conn.close()
            return jsonify({"message": f"Expense {expense_id} deleted successfully"}), 200
        except Exception as e:
            conn.close()
            return jsonify({"error": str(e)}), 500


# -------------------------------------------------
# SINGLE EXPENSE DETAILS
# -------------------------------------------------
@app.route("/api/expenses/details/<int:expense_id>", methods=["GET"])
def details(expense_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cursor.execute("SELECT * FROM expenses WHERE id = %s;", (expense_id,))
        expense = cursor.fetchone()
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500

    conn.close()

    # ✅ Return None (null) if no expense found
    return jsonify(expense or None), 200


# -------------------------------------------------
# INCOME ENDPOINT (GET, POST)
# -------------------------------------------------
@app.route("/api/income/<int:user_id>", methods=["GET", "POST"])
def incomes(user_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM income WHERE user_id = %s;", (user_id,))
        incomes = cursor.fetchall()
        conn.close()
        # ✅ Always return list (even if empty)
        return jsonify(incomes or []), 200

    if request.method == "POST":
        data = request.get_json()
        required_fields = ["amount", "source", "date_received", "notes", "name"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400

        sql = """
            INSERT INTO income (amount, notes, date_received, name, user_id, source)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id;
        """
        cursor.execute(sql, (
            data.get("amount"),
            data.get("notes"),
            data.get("date_received"),
            data.get("name"),
            user_id,
            data.get("source")
        ))
        income_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()
        return jsonify({"message": f"Income {income_id} created for user {user_id}"}), 201


# -------------------------------------------------
# BUDGETS ENDPOINT (GET, POST)
# -------------------------------------------------
@app.route("/api/budgets/<int:user_id>", methods=["GET", "POST"])
def budgets(user_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM budget WHERE user_id = %s;", (user_id,))
        budgets = cursor.fetchall()
        conn.close()
        # ✅ Return empty list instead of error
        return jsonify(budgets or []), 200

    if request.method == "POST":
        data = request.get_json()
        required_fields = ["name", "total_amount", "start_date", "end_date"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400

        sql = """
            INSERT INTO budget (name, total_amount, start_date, end_date, user_id, income_id)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id;
        """
        cursor.execute(sql, (
            data.get("name"),
            data.get("total_amount"),
            data.get("start_date"),
            data.get("end_date"),
            user_id,
            data.get("income_id")
        ))
        budget_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()
        return jsonify({"message": f"Budget {budget_id} created for user {user_id}"}), 201


# -------------------------------------------------
# BUDGET CATEGORIES (GET, POST)
# -------------------------------------------------
@app.route("/api/budgetCategories/<int:budget_id>", methods=["GET", "POST"])
def categories(budget_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM budget_categories WHERE budget_id = %s;", (budget_id,))
        categories = cursor.fetchall()
        conn.close()
        return jsonify(categories or []), 200

    if request.method == "POST":
        data = request.get_json()
        required_fields = ["name", "description", "allocated_amount"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400

        sql = """
            INSERT INTO budget_categories (name, description, allocated_amount, budget_id)
            VALUES (%s, %s, %s, %s)
            RETURNING id;
        """
        cursor.execute(sql, (
            data.get("name"),
            data.get("description"),
            data.get("allocated_amount"),
            budget_id
        ))
        category_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()
        return jsonify({"message": f"Category {category_id} created for budget {budget_id}"}), 201


# -------------------------------------------------
# EXPENSES UNDER A SPECIFIC CATEGORY
# -------------------------------------------------
@app.route("/api/budgetCategories/expenses/<int:category_id>", methods=["GET"])
def categoryBudgets(category_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    cursor.execute("SELECT * FROM expenses WHERE category_id = %s;", (category_id,))
    expenses = cursor.fetchall()
    conn.close()
    # ✅ Return empty list for no data
    return jsonify(expenses or []), 200
# -------------------------------------------------
#  BUDGET DETAILS
# -------------------------------------------------
@app.route("/api/budget/<int:budget_id>", methods=["GET"])
def budgetDetails(budget_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    cursor.execute("SELECT * FROM budget WHERE id = %s;", (budget_id,))
    budgetDetails = cursor.fetchone()
    conn.close()

    return jsonify(budgetDetails or []), 200
# -------------------------------------------------
# MAIN ENTRY POINT
# -------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
