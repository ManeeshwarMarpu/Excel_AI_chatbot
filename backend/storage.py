# storage.py
import sqlite3
import json

conn = sqlite3.connect("chat.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS chats (
  workbook_id TEXT,
  messages TEXT
)
""")
conn.commit()

def load_chat(workbook_id):
    cur.execute("SELECT messages FROM chats WHERE workbook_id=?", (workbook_id,))
    row = cur.fetchone()
    return json.loads(row[0]) if row else []

def save_chat(workbook_id, messages):
    cur.execute("DELETE FROM chats WHERE workbook_id=?", (workbook_id,))
    cur.execute(
        "INSERT INTO chats VALUES (?, ?)",
        (workbook_id, json.dumps(messages))
    )
    conn.commit()
