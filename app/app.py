import os
import time
from flask import Flask, jsonify, render_template_string, request
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("APP_SECRET", "dev-secret")

DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
DB_NAME = os.environ.get("DB_NAME", "myapp")
DB_USER = os.environ.get("DB_USER", "app_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "secure_password")
APP_PORT = int(os.environ.get("APP_PORT", "3000"))
API_KEY = os.environ.get("API_KEY", "")

INITIAL_ITEMS = [
    ("Сервер базы данных PostgreSQL", "Серверы"),
    ("Веб-сервер приложений Flask", "Серверы"),
    ("Коммутатор доступа L2", "Сеть"),
    ("Маршрутизатор пограничный", "Сеть"),
    ("Хранилище резервных копий", "Хранение"),
]

HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Учёт узлов инфраструктуры</title>
  <style>
    body { font-family: Arial, sans-serif; background: #f8f9fa; color: #212529; margin: 0; padding: 28px; }
    .wrap { max-width: 820px; margin: 0 auto; background: #fff; padding: 24px; border: 1px solid #dee2e6; border-radius: 6px; }
    h1 { font-size: 22px; margin: 0 0 8px; }
    .status { font-size: 14px; color: #198754; margin-bottom: 18px; }
    table { width: 100%; border-collapse: collapse; font-size: 14px; }
    th, td { padding: 10px 12px; text-align: left; border: 1px solid #dee2e6; }
    th { background: #e9ecef; }
    .footer { margin-top: 16px; font-size: 12px; color: #6c757d; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Учёт узлов инфраструктуры</h1>
    <div class="status">БД подключена ({{ db_name }}) &bull; Всего записей: <span id="items-count">{{ items|length }}</span></div>
    <table>
      <thead>
        <tr><th>ID</th><th>Наименование</th><th>Категория</th><th>Дата добавления</th></tr>
      </thead>
      <tbody>
        {% for item in items %}
        <tr data-row="item">
          <td>{{ item.id }}</td>
          <td>{{ item.title }}</td>
          <td>{{ item.category }}</td>
          <td>{{ item.created_at }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
    <div class="footer">Эндпоинты: /health, /api/data (X-API-Key), /api/items/count</div>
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


def init_db(retries: int = 10, delay: float = 1.5):
    last_err = None
    for _ in range(retries):
        try:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS items (
                            id SERIAL PRIMARY KEY,
                            title TEXT NOT NULL UNIQUE,
                            category TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        );
                        """
                    )
                    cur.executemany(
                        "INSERT INTO items (title, category) VALUES (%s, %s) ON CONFLICT (title) DO NOTHING;",
                        INITIAL_ITEMS,
                    )
                conn.commit()
            return
        except Exception as exc:
            last_err = exc
            time.sleep(delay)
    raise RuntimeError(f"PostgreSQL init failed: {last_err}")


init_db()


@app.route("/")
def index():
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, title, category, to_char(created_at, 'YYYY-MM-DD HH24:MI:SS') AS created_at FROM items ORDER BY id;")
            items = cur.fetchall()
    return render_template_string(HTML_TEMPLATE, items=items, db_name=DB_NAME)


@app.route("/health")
def health():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1;")
            cur.fetchone()
    return jsonify({"status": "ok", "database": "connected"}), 200


@app.route("/api/data")
def api_data():
    if API_KEY and request.headers.get("X-API-Key") != API_KEY:
        return jsonify({"error": "invalid api key"}), 401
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
