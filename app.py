import os
import re
import sqlite3
from contextlib import closing
from decimal import Decimal
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["DB_PATH"] = os.getenv("DB_PATH", "data/finance.db")


def init_db():
    database = Path(app.config["DB_PATH"])
    database.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(database)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS operations (
                id INTEGER PRIMARY KEY,
                kind TEXT NOT NULL CHECK (kind IN ('income', 'expense')),
                amount INTEGER NOT NULL CHECK (amount > 0),
                description TEXT NOT NULL
            )
        """)


@app.template_filter("money")
def money(amount):
    return format(Decimal(amount) / 100, ",.2f").replace(",", " ").replace(".", ",")


@app.route("/", methods=["GET", "POST"])
def home():
    error = None

    with closing(sqlite3.connect(app.config["DB_PATH"])) as db, db:
        if request.method == "POST":
            kind = request.form.get("kind", "")
            amount = request.form.get("amount", "").strip().replace(",", ".")
            description = request.form.get("description", "").strip()

            if kind not in {"income", "expense"}:
                error = "Выбери доход или расход."
            elif not re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,2})?", amount) or Decimal(amount) <= 0:
                error = "Введи положительную сумму, максимум два знака после запятой."
            elif not description:
                error = "Введи описание операции."
            else:
                amount_in_tiyn = int(Decimal(amount) * 100)
                db.execute(
                    "INSERT INTO operations (kind, amount, description) VALUES (?, ?, ?)",
                    (kind, amount_in_tiyn, description),
                )
                return redirect(url_for("home"), code=303)

        operations = db.execute(
            "SELECT kind, amount, description FROM operations ORDER BY id DESC"
        ).fetchall()

    income = sum(amount for kind, amount, _ in operations if kind == "income")
    expense = sum(amount for kind, amount, _ in operations if kind == "expense")

    return render_template(
        "index.html",
        operations=operations,
        income=income,
        expense=expense,
        balance=income - expense,
        error=error,
    ), (400 if error else 200)


if __name__ == "__main__":
    init_db()
    app.run(host=os.getenv("APP_HOST", "127.0.0.1"), port=8000)