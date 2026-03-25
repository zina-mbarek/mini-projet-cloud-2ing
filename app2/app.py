from flask import Flask, request, jsonify
import psycopg2
import redis
import time
import json

app = Flask(__name__)

cache = redis.Redis(host='redis', port=6379, decode_responses=True)

def get_db():
    for tentative in range(10):
        try:
            conn = psycopg2.connect(
                host="db",
                database="tasks",
                user="admin",
                password="admin"
            )
            return conn
        except Exception:
            print(f"Tentative {tentative+1}/10 - PostgreSQL pas encore pret...")
            time.sleep(3)
    raise Exception("Impossible de se connecter a PostgreSQL")

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id    SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            done  BOOLEAN DEFAULT FALSE
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route('/tasks', methods=['GET'])
def get_tasks():
    cached = cache.get('all_tasks')
    if cached:
        return jsonify({"source": "cache Redis", "tasks": json.loads(cached)})

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
    rows = cur.fetchall()
    tasks = [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]
    cur.close()
    conn.close()

    cache.setex('all_tasks', 30, json.dumps(tasks))
    return jsonify({"source": "PostgreSQL", "tasks": tasks})

@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({"erreur": "Il faut envoyer un champ title"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (title) VALUES (%s) RETURNING id", (data['title'],))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    cache.delete('all_tasks')
    return jsonify({"message": "Tache creee", "id": new_id}), 201

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    if not deleted:
        return jsonify({"erreur": f"Tache {task_id} introuvable"}), 404

    cache.delete('all_tasks')
    return jsonify({"message": f"Tache {task_id} supprimee"})

@app.route('/health')
def health():
    visits = cache.incr('visit_count')
    return jsonify({"status": "ok", "visites_totales": visits})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
