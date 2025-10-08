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

        sql = """INSERT INTO expenses (amount, details, expense_date, name, user_id)
                 VALUES (%s, %s, %s, %s, %s) RETURNING id;"""
        cursor.execute(sql, (
            data["amount"],
            data["details"],
            data["expense_date"],
            data["name"],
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
    

@app.route("/api/budget/<int:user_id>", methods=["GET", "POST"])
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
        


# MAIN 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
