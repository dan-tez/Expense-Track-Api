from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

#DATABASE CONNECTION 
def db_connection():
    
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


#EXPENSES 
@app.route("/api/expenses/<int:user_id>", methods=["GET", "POST"])
def expenses(user_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM expenses WHERE user_id = %s;", (user_id,))
        expenses = cursor.fetchall()
        conn.close()
        if expenses:
            return jsonify(expenses), 200
        else:
            return jsonify({"error": "No expenses found for this user"}), 404

    if request.method == "POST":
        data = request.get_json()
        required_fields = ["amount", "details", "expense_date", "name"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400

        sql = """INSERT INTO expenses (amount, details, expense_date, name, budget_id, category_id, user_id)
                 VALUES (%s, %s, %s, %s, %s,%s, %s) RETURNING id;"""
        cursor.execute(sql, (
            data["amount"],
            data["details"],
            data["expense_date"],
            data["name"],
            data["budget_id"],
            data["category_id"],
            user_id
        ))
        expense_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()
        return jsonify({"message": f"Expense {expense_id} created for user {user_id}"}), 201


# SINGLE EXPENSE 
@app.route("/api/expense/<int:expense_id>", methods=["PUT", "DELETE"])
def single_expense(expense_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "PUT":
        data = request.get_json()
        required_fields = ["amount", "details", "expense_date", "name"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400

        sql = """UPDATE expenses
                 SET amount = %s, details = %s, expense_date = %s, name = %s
                 WHERE id = %s"""
        cursor.execute(sql, (
            data["amount"],
            data["details"],
            data["expense_date"],
            data["name"],
            expense_id
        ))
        conn.commit()
        conn.close()
        return jsonify({"message": f"Expense {expense_id} updated successfully"}), 200

    if request.method == "DELETE":
        cursor.execute("DELETE FROM expenses WHERE id = %s;", (expense_id,))
        conn.commit()
        conn.close()
        return jsonify({"message": f"Expense {expense_id} deleted successfully"}), 200

@app.route("/api/expenses/details/<int:expense_id>", methods = ["GET"])
def details(expense_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    cursor = conn.cursor(cursor_factory=RealDictCursor)


    try:
        # Log the incoming ID for debugging
        print(f"Fetching expense with ID: {expense_id}")

        cursor.execute("SELECT * FROM expenses WHERE id = %s;", (expense_id,))
        expense = cursor.fetchone()  # fetch a single row

        # Log the query result for debugging
        print(f"DB returned: {expense}")

    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500

    conn.close()

    if expense:
        return jsonify(expense), 200
    else:
        return jsonify({"error": f"No budget found for ID {id}"}), 404


# INCOME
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
        if incomes:
            return jsonify(incomes), 200
        else:
            return jsonify({"error": "No income found for this user"}), 404

    if request.method == "POST":
        data = request.get_json()
        required_fields = ["amount", "source", "date_received", "notes", "name"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400     
        

        sql = """INSERT INTO income (amount, notes, date_received, name, user_id, source)
                 VALUES (%s, %s, %s, %s, %s, %s) RETURNING id;"""
        cursor.execute(sql, (
            data["amount"],
            data["notes"],
            data["date_received"],
            data["name"],
            user_id,
            data["source"]
        ))
        income_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()
        return jsonify({"message": f"Income {income_id} created for user {user_id}"}), 201
    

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
        if incomes:
            return jsonify(budgets), 200
        else:
            return jsonify({"error": "No budget found for this user"}), 404
        
    if request.method == "POST":
        data = request.get_json()
        required_fields = ["name", "total_amount", "start_date", "end_date"]
        missing = [f for f in required_fields if f not in data or not data[f]]
        if missing:
            return jsonify({
                "error": "Missing one or more fields",
                "missing_fields": missing
            }), 400     
        

        sql = """INSERT INTO budget (name, total_amount, start_date, end_date, user_id, income_id)
                 VALUES (%s, %s, %s, %s, %s, %s) RETURNING id;"""
        cursor.execute(sql, (
            data["name"],
            data["total_amount"],
            data["start_date"],
            data["end_date"],
            user_id,
            data["income_id"]
        ))
        budget_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()
        return jsonify({"message": f"Budget {budget_id} created for user {user_id}"}), 201
        
@app.route("/api/budget/<int:id>", methods=["GET"])
def get_budget(id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = conn.cursor(cursor_factory=RealDictCursor)

    try:
        # Log the incoming ID for debugging
        print(f"Fetching budget with ID: {id}")

        cursor.execute("SELECT * FROM budget WHERE id = %s;", (id,))
        budget = cursor.fetchone()  # fetch a single row

        # Log the query result for debugging
        print(f"DB returned: {budget}")

    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500

    conn.close()

    if budget:
        return jsonify(budget), 200
    else:
        return jsonify({"error": f"No budget found for ID {id}"}), 404


@app.route("/api/budgetCategories/<int:budget_id>", methods = ["GET", "POST"])
def categories(budget_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM budget_categories WHERE budget_id = %s;", (budget_id,))
        categories = cursor.fetchall()
        conn.close()
        if incomes:
            return jsonify(categories), 200
        else:
            return jsonify({"error": "No categories found for this budget"}), 404

    if request.method == "POST":
            data = request.get_json()
            required_fields = ["name", "description", "allocated_amount"]
            missing = [f for f in required_fields if f not in data or not data[f]]
            if missing:
                return jsonify({
                    "error": "Missing one or more fields",
                    "missing_fields": missing
                }), 400     
            

            sql = """INSERT INTO budget_categories (name, description, allocated_amount, budget_id)
                    VALUES (%s, %s, %s, %s) RETURNING id;"""
            cursor.execute(sql, (
                data["name"],
                data["description"],
                data["allocated_amount"],
                budget_id
            ))
            category_id = cursor.fetchone()["id"]
            conn.commit()
            conn.close()
            return jsonify({"message": f"Category {category_id} created for budget {budget_id}"}), 201


@app.route("/api/budgetCategories/expenses/<int:category_id>", methods=["GET"])
def categoryBudgets(category_id):
    conn = db_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM expenses WHERE category_id = %s;", (category_id,))
        expenses = cursor.fetchall()
        conn.close()
        if expenses:
            return jsonify(expenses), 200
        else:
            return jsonify({"error": "No expenses found for this user"}), 404



# MAIN 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
