from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

def db_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="Expense-Track",
            user="postgres",
            password="Dantez187?"
        )
        return conn
    except psycopg2.Error as e:
        print(f"Database connection error: {e}")
        return None


#GET all expenses for a user OR create new one
@app.route("/api/expenses/<int:user_id>", methods=["GET", "POST"])
def expenses(user_id):
    conn = db_connection()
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
        new_amount = data.get("amount")
        new_details = data.get("details")
        new_expense_date = data.get("expense_date")
        new_name = data.get("name")
        print("📥 Received JSON:", data)

        if not all([new_amount, new_details, new_expense_date, new_name]):
            return jsonify({"error": "Missing one or more fields"}), 400

        sql = """INSERT INTO expenses (amount, details, expense_date, name, user_id)
                 VALUES (%s, %s, %s, %s, %s) RETURNING id;"""
        cursor.execute(sql, (new_amount, new_details, new_expense_date, new_name, user_id))
        expense_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()

        return jsonify({"message": f"Expense {expense_id} created for user {user_id}"}), 201


#update or delete an expense

@app.route("/api/expense/<int:expense_id>", methods=["PUT", "DELETE"])
def single_expense(expense_id):
    conn = db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "PUT":
        data = request.get_json()
        author = data.get("author")
        details = data.get("details")
        expense_date = data.get("expense_date")
        name = data.get("name")

        sql = """UPDATE expenses
                 SET amount = %s, details = %s, expense_date = %s, name = %s
                 WHERE id = %s"""
        cursor.execute(sql, (author, details, expense_date, name, expense_id))
        conn.commit()
        conn.close()

        return jsonify({"message": f"Expense {expense_id} updated successfully"}), 200

    if request.method == "DELETE":
        cursor.execute("DELETE FROM expenses WHERE id = %s;", (expense_id,))
        conn.commit()
        conn.close()

        return jsonify({"message": f"Expense {expense_id} deleted successfully"}), 200

@app.route("/api/income/<int:user_id>", methods=["GET" , "POST"])
def incomes(user_id):
    conn = db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    if request.method == "GET":
        cursor.execute("SELECT * FROM income WHERE user_id = %s;", (user_id,))
        incomes = cursor.fetchall()
        conn.close()
        if expenses:
            return jsonify(incomes), 200
        else:
            return jsonify({"error": "No income found for this user"}), 404

    if request.method == "POST":
        data = request.get_json()
        new_amount = data.get("amount")
        new_source = data.get("source")
        new_date = data.get("date_received")
        notes = data.get("notes")
        new_name = data.get("name")
        print("📥 Received JSON:", data)

        required_fields = ["amount", "source", "date_received", "notes", "name"]

    # Find which fields are missing
        missing_fields = [field for field in required_fields if field not in data or not data[field]]

        if not all([new_amount, new_source, new_date, notes , new_name]):
            return jsonify({"error": "Missing one or more fields",
                            "missing_fields": missing_fields}), 400

        sql = """INSERT INTO income (amount, notes, date_received, name, user_id,source)
                 VALUES (%s, %s, %s, %s, %s,%s) RETURNING id;"""
        cursor.execute(sql, (new_amount,notes, new_date, new_name, user_id, new_source))
        income_id = cursor.fetchone()["id"]
        conn.commit()
        conn.close()

        return jsonify({"message": f"Expense {income_id} created for user {user_id}"}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
