"""Quote Generator with History — VirtualWorks Task 5.

Fetches a random quote from an external API
(https://dummyjson.com/quotes/random — free, no key needed) and displays it.
Each fetched quote is saved in a SQLite database and shown as history,
newest first. This task teaches API integration and external data handling.

If the quote API is unreachable, the app shows a clear message instead of
crashing, and no (empty) history row is saved.

Run:
    python -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python app.py
Then open http://127.0.0.1:5000
"""

import json
import os
import sqlite3
import urllib.error
import urllib.request
from datetime import datetime, timezone

from flask import Flask, g, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "quotes.db")
QUOTE_API_URL = "https://dummyjson.com/quotes/random"

app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        db.execute(
            """CREATE TABLE IF NOT EXISTS quotes (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   text TEXT NOT NULL,
                   author TEXT NOT NULL,
                   fetched_at TEXT NOT NULL
               )"""
        )
        db.commit()


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fetch_random_quote():
    """Fetch one random quote from the external API.

    Returns (text, author), or (None, None) if the API cannot be reached
    or returns something unexpected.
    """
    try:
        req = urllib.request.Request(
            QUOTE_API_URL,
            headers={
                "Accept": "application/json",
                # A plain "Python-urllib/..." UA gets a 403 from some
                # egress proxies; identify the app instead.
                "User-Agent": "QuoteGenerator/1.0 (VirtualWorks Task 5)",
            },
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError):
        return None, None
    text = (data.get("quote") or "").strip()
    author = (data.get("author") or "").strip()
    if not text:
        return None, None
    return text, author or "Unknown"


def get_history():
    rows = get_db().execute(
        "SELECT * FROM quotes ORDER BY id DESC"
    ).fetchall()
    return rows


@app.route("/")
def index():
    init_db()
    history = get_history()
    latest = history[0] if history else None
    return render_template(
        "index.html",
        latest=latest,
        history=history,
        error=request.args.get("error") or None,
    )


@app.route("/new-quote", methods=["POST"])
def new_quote():
    """Fetch a new quote, save it as history, and show it."""
    init_db()
    text, author = fetch_random_quote()
    if text is None:
        return redirect(url_for("index", error="api_unreachable"))
    db = get_db()
    db.execute(
        "INSERT INTO quotes (text, author, fetched_at) VALUES (?, ?, ?)",
        (text, author, now_iso()),
    )
    db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
