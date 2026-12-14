"""Серверные HTML-страницы, cookie session, SQLite; локальный учебный стенд."""

import json
import os
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from coursework.trailshop.domain import quote, search
from coursework.trailshop.storage import connect, initialize


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SHOP_SECRET") or secrets.token_hex(32),
        DATABASE=os.environ.get("SHOP_DB", "trailshop.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16384,
    )
    app.config.update(config or {})
    initialize(app.config["DATABASE"])

    def protected(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user" not in session:
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped

    @app.before_request
    def csrf():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(24)
        if request.method == "POST" and not secrets.compare_digest(
            session["csrf"], request.form.get("csrf", "")
        ):
            abort(400)

    @app.get("/")
    def index():
        query = request.args.get("q", "")
        return render_template("catalog.html", products=search(query), query=query)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            email = request.form.get("email", "").strip().casefold()
            password = request.form.get("password", "")
            if "@" not in email or len(email) > 200 or not 8 <= len(password) <= 128:
                flash("Проверьте email и пароль (8–128 символов)")
                return render_template("auth.html", register=True), 400
            try:
                with connect(app.config["DATABASE"]) as db:
                    db.execute(
                        "INSERT INTO users(email,password) VALUES (?,?)",
                        (email, generate_password_hash(password)),
                    )
            except sqlite3.IntegrityError:
                flash("Этот email уже зарегистрирован")
                return render_template("auth.html", register=True), 409
            flash("Аккаунт создан. Войдите в магазин")
            return redirect(url_for("login"))
        return render_template("auth.html", register=True)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            with connect(app.config["DATABASE"]) as db:
                user = db.execute(
                    "SELECT * FROM users WHERE email=?",
                    (request.form.get("email", "").strip().casefold(),),
                ).fetchone()
            if user is None or not check_password_hash(
                user["password"], request.form.get("password", "")
            ):
                flash("Неверные учётные данные")
                return render_template("auth.html", register=False), 401
            session.clear()
            session.update(user=user["id"], csrf=secrets.token_hex(24), cart={})
            return redirect(url_for("index"))
        return render_template("auth.html", register=False)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.post("/cart/<sku>")
    @protected
    def add(sku):
        try:
            quantity = int(request.form.get("quantity", "1"))
            cart = dict(session.get("cart", {}))
            cart[sku] = cart.get(sku, 0) + quantity
            if quantity <= 0:
                raise ValueError("Количество должно быть положительным")
            quote(cart)
        except ValueError as error:
            return str(error), 400
        session["cart"] = cart
        flash("Снаряжение добавлено")
        return redirect(url_for("basket"))

    @app.get("/cart")
    @protected
    def basket():
        rows, total = quote(session.get("cart", {}))
        return render_template("cart.html", rows=rows, total=total)

    @app.post("/remove/<sku>")
    @protected
    def remove(sku):
        cart = dict(session.get("cart", {}))
        cart.pop(sku, None)
        session["cart"] = cart
        return redirect(url_for("basket"))

    @app.post("/checkout")
    @protected
    def checkout():
        rows, total = quote(session.get("cart", {}))
        address = request.form.get("address", "").strip()
        if not rows or not 10 <= len(address) <= 300:
            return "Нужны товары и адрес длиной 10–300 символов", 400
        with connect(app.config["DATABASE"]) as db:
            db.execute(
                "INSERT INTO orders(user_id,address,total,items) VALUES (?,?,?,?)",
                (session["user"], address, total, json.dumps(rows, ensure_ascii=False)),
            )
        session["cart"] = {}
        return redirect(url_for("orders"))

    @app.get("/orders")
    @protected
    def orders():
        with connect(app.config["DATABASE"]) as db:
            history = db.execute(
                "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC", (session["user"],)
            ).fetchall()
        return render_template("orders.html", orders=history)

    return app


if __name__ == "__main__":
    from waitress import serve

    Path("artifacts").mkdir(exist_ok=True)
    serve(create_app(), host="127.0.0.1", port=int(os.environ.get("PORT", "5050")))
