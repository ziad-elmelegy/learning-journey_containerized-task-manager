
import os
import time
import psycopg

from flask import Flask, jsonify, request
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

app = Flask(__name__)

DATABASE_URL = os.environ["DATABASE_URL"]


def get_connection():
    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row,
        connect_timeout=3
    )


def initialize_database():
    for attempt in range(10):
        try:
            with get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(200) NOT NULL,
                        description TEXT DEFAULT '',
                        completed BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMPTZ DEFAULT NOW()
                    )
                """)
            return
        except psycopg.OperationalError:
            if attempt == 9:
                raise
            time.sleep(2)


@app.get("/api/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return jsonify(status="healthy", database="connected"), 200
    except psycopg.Error:
        return jsonify(status="unhealthy", database="disconnected"), 503


@app.get("/api/tasks")
def get_tasks():
    with get_connection() as conn:
        tasks = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    return jsonify(tasks), 200


@app.get("/api/tasks/<int:task_id>")
def get_task(task_id):
    with get_connection() as conn:
        task = conn.execute(
            "SELECT * FROM tasks WHERE id = %s",
            (task_id,)
        ).fetchone()

    if not task:
        return jsonify(error="Task not found"), 404

    return jsonify(task), 200


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    description = data.get("description", "").strip()

    if not title:
        return jsonify(error="Title is required"), 400

    if len(title) > 200:
        return jsonify(error="Title is too long"), 400

    with get_connection() as conn:
        task = conn.execute(
            """
            INSERT INTO tasks (title, description)
            VALUES (%s, %s)
            RETURNING *
            """,
            (title, description)
        ).fetchone()

    return jsonify(task), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}

    title = data.get("title")
    description = data.get("description")
    completed = data.get("completed")

    if title is not None:
        title = title.strip()
        if not title or len(title) > 200:
            return jsonify(error="Invalid title"), 400

    if description is not None:
        description = description.strip()

    if completed is not None and not isinstance(completed, bool):
        return jsonify(error="completed must be boolean"), 400

    with get_connection() as conn:
        task = conn.execute(
            """
            UPDATE tasks
            SET
                title = COALESCE(%s, title),
                description = COALESCE(%s, description),
                completed = COALESCE(%s, completed)
            WHERE id = %s
            RETURNING *
            """,
            (title, description, completed, task_id)
        ).fetchone()

    if not task:
        return jsonify(error="Task not found"), 404

    return jsonify(task), 200


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    with get_connection() as conn:
        task = conn.execute(
            "DELETE FROM tasks WHERE id = %s RETURNING id",
            (task_id,)
        ).fetchone()

    if not task:
        return jsonify(error="Task not found"), 404

    return jsonify(message="Task deleted"), 200


initialize_database()
