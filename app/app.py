import os
import time
from flask import Flask, jsonify, render_template_string
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("APP_SECRET", "default-secret")

DB_HOST = os.environ.get("INTERNAL_DB_HOST", os.environ.get("DB_HOST", "db"))
DB_PORT = int(os.environ.get("INTERNAL_DB_PORT", os.environ.get("DB_PORT", "5432")))
DB_NAME = os.environ.get("DB_NAME", "myapp")
DB_USER = os.environ.get("DB_USER", "app_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "secure_password")
APP_PORT = int(os.environ.get("APP_PORT", "3000"))

SEED_ITEMS = [
    ("GitHub Actions Self-Hosted Runner", "CI/CD"),
    ("Docker Compose Full-Stack", "Containers"),
    ("GitHub Secrets & .env", "Security"),
    ("PostgreSQL Integration Test", "Database"),
    ("Build & Deployment Artifacts", "Artifacts"),
]

HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>DevOps SR-3 — Full-Stack CI/CD App</title>
  <style>
    body { font-family: 'Segoe UI', system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 32px; }
    .container { max-width: 860px; margin: 0 auto; }
    h1 { color: #38bdf8; margin-bottom: 8px; }
    .badge { display: inline-block; background: #065f46; color: #a7f3d0; padding: 4px 12px; border-radius: 999px; font-size: 14px; margin-bottom: 24px; }
    table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; }
    th, td { padding: 12px 16px; text-align: left; border-bottom: 1px solid #334155; }
    th { background: #334155; color: #f8fafc; font-weight: 600; }
    .meta { margin-top: 20px; color: #94a3b8; font-size: 13px; }
  </style>
</head>
<body>
  <div class="container">
    <h1>DevOps SR-3: CI/CD Full-Stack Application</h1>
    <div class="badge">PostgreSQL Connected &bull; Total items: <span id="items-count">{{ items|length }}</span></div>
    <table>
      <thead>
        <tr><th>ID</th><th>Название</th><th>Категория</th><th>Создано</th></tr>
      </thead>
      <tbody>
        {% for item in items %}
        <tr>
          <td>{{ item.id }}</td>
          <td>{{ item.title }}</td>
          <td>{{ item.category }}</td>
          <td>{{ item.created_at }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    <div class="meta">Database: {{ db_name }} &bull; Port: {{ app_port }} &bull; API endpoints: /health, /api/data, /api/items/count</div>
  </div>
</body>
</html>
"""


def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def init_db(retries: int = 15, delay: float = 1.5):
    last_err = None
    for _ in range(retries):
        try:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS items (
                            id SERIAL PRIMARY KEY,
                            title TEXT NOT NULL,
                            category TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        );
                        """
                    )
                    cur.execute("SELECT COUNT(*) FROM items;")
                    if cur.fetchone()[0] == 0:
                        cur.executemany(
                            "INSERT INTO items (title, category) VALUES (%s, %s);",
                            SEED_ITEMS,
                        )
                conn.commit()
            return
        except Exception as exc:
            last_err = exc
            time.sleep(delay)
    raise RuntimeError(f"Failed to initialize PostgreSQL: {last_err}")


init_db()


@app.route("/")
def index():
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, title, category, created_at FROM items ORDER BY id;")
            items = cur.fetchall()
    return render_template_string(
        HTML_TEMPLATE, items=items, db_name=DB_NAME, app_port=APP_PORT
    )


@app.route("/health")
def health():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
    return jsonify({"status": "ok", "database": "connected"}), 200


@app.route("/api/data")
def api_data():
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, title, category, created_at::text FROM items ORDER BY id;")
            items = cur.fetchall()
    return jsonify({"count": len(items), "items": items}), 200


@app.route("/api/items/count")
def api_items_count():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM items;")
            count = cur.fetchone()[0]
    return str(count), 200, {"Content-Type": "text/plain; charset=utf-8"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=APP_PORT)
