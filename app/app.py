from flask import Flask, request, jsonify, render_template_string
import psycopg2
import os
import time

app = Flask(__name__)

def get_db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        database=os.environ.get("DB_NAME", "notesdb"),
        user=os.environ.get("DB_USER", "admin"),
        password=os.environ.get("DB_PASS", "secret123")
    )

def init_db():
    for i in range(10):
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            return
        except Exception:
            time.sleep(2)

HTML = """
<!DOCTYPE html>
<html>
<head><title>Notes App</title>
<style>
  body { font-family: Arial; max-width: 600px; margin: 40px auto; padding: 20px; }
  input { width: 70%; padding: 8px; }
  button { padding: 8px 16px; background: #007bff; color: white; border: none; cursor: pointer; }
  ul { list-style: none; padding: 0; }
  li { background: #f4f4f4; margin: 8px 0; padding: 12px; border-radius: 4px; }
</style>
</head>
<body>
  <h1>Notes App</h1>
  <input id="note" placeholder="Write a note..." />
  <button onclick="addNote()">Add</button>
  <ul id="list"></ul>
  <script>
    async function load() {
      const res = await fetch('/notes');
      const data = await res.json();
      document.getElementById('list').innerHTML =
        data.map(n => '<li>' + n.content + ' <small>(' + n.created_at + ')</small></li>').join('');
    }
    async function addNote() {
      const content = document.getElementById('note').value;
      if (!content) return;
      await fetch('/notes', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({content})
      });
      document.getElementById('note').value = '';
      load();
    }
    load();
  </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/notes', methods=['GET'])
def get_notes():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, content, created_at FROM notes ORDER BY created_at DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{"id": r[0], "content": r[1], "created_at": str(r[2])} for r in rows])

@app.route('/notes', methods=['POST'])
def add_note():
    data = request.get_json()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO notes (content) VALUES (%s)", (data['content'],))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "ok"}), 201

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
