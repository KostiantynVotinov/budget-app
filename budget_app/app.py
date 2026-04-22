from flask import Flask, render_template, request, jsonify
import sqlite3, json, os
from datetime import datetime

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "budget.db")

CATEGORIES = [
    {"id": "food",          "name": "Їжа",       "en": "Food"},
    {"id": "transport",     "name": "Транспорт",  "en": "Transport"},
    {"id": "health",        "name": "Здоров'я",   "en": "Health"},
    {"id": "entertainment", "name": "Розваги",    "en": "Entertainment"},
    {"id": "clothing",      "name": "Одяг",       "en": "Clothing"},
    {"id": "education",     "name": "Освіта",     "en": "Education"},
    {"id": "utilities",     "name": "Комунальні", "en": "Utilities"},
    {"id": "other",         "name": "Інше",       "en": "Other"},
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS members (
                id    TEXT PRIMARY KEY,
                name  TEXT NOT NULL,
                color TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS expenses (
                id          TEXT PRIMARY KEY,
                member_id   TEXT NOT NULL,
                description TEXT NOT NULL,
                amount      REAL NOT NULL,
                category    TEXT NOT NULL,
                date        TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
        """)

init_db()

def get_budget():
    with get_db() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key='budget'").fetchone()
        return json.loads(row["value"]) if row else {"month_budget": 0, "member_budgets": {}}

def save_budget(data):
    with get_db() as conn:
        conn.execute(
            "INSERT INTO settings(key,value) VALUES('budget',?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (json.dumps(data),)
        )

@app.route("/")
def index():
    return render_template("index.html", categories=CATEGORIES)

@app.route("/api/data")
def get_data():
    month = request.args.get("month", datetime.now().strftime("%Y-%m"))
    with get_db() as conn:
        members  = [dict(r) for r in conn.execute("SELECT * FROM members ORDER BY rowid").fetchall()]
        expenses = [dict(r) for r in conn.execute(
            "SELECT * FROM expenses WHERE date LIKE ? ORDER BY date DESC", (month+"%",)
        ).fetchall()]
    bdg = get_budget()
    return jsonify({"members": members, "expenses": expenses,
                    "budget": bdg.get("member_budgets", {}),
                    "month_budget": bdg.get("month_budget", 0),
                    "categories": CATEGORIES})

@app.route("/api/members", methods=["POST"])
def add_member():
    body  = request.json
    name  = body["name"].strip()
    color = body.get("color", "#FF6B6B")
    mid   = str(datetime.now().timestamp()).replace(".", "_") + "_" + name.lower()
    with get_db() as conn:
        conn.execute("INSERT INTO members(id,name,color) VALUES(?,?,?)", (mid, name, color))
    return jsonify({"id": mid, "name": name, "color": color})

@app.route("/api/members/<member_id>", methods=["DELETE"])
def delete_member(member_id):
    with get_db() as conn:
        conn.execute("DELETE FROM members  WHERE id=?", (member_id,))
        conn.execute("DELETE FROM expenses WHERE member_id=?", (member_id,))
    return jsonify({"ok": True})

@app.route("/api/expenses", methods=["POST"])
def add_expense():
    body = request.json
    eid  = str(datetime.now().timestamp()).replace(".", "_")
    date = body.get("date") or datetime.now().strftime("%Y-%m-%d")
    with get_db() as conn:
        conn.execute(
            "INSERT INTO expenses(id,member_id,description,amount,category,date) VALUES(?,?,?,?,?,?)",
            (eid, body["member_id"], body["description"],
             float(body["amount"]), body.get("category","other"), date)
        )
    return jsonify({"id": eid, **body, "date": date})

@app.route("/api/expenses/<expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    with get_db() as conn:
        conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    return jsonify({"ok": True})

@app.route("/api/budget", methods=["POST"])
def update_budget():
    body = request.json
    save_budget({"month_budget": body.get("month_budget", 0),
                 "member_budgets": body.get("budget", {})})
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
