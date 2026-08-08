import sqlite3
from datetime import datetime
from config import DB_NAME

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    step INTEGER,
                    logic TEXT,
                    thought TEXT,
                    command TEXT,
                    result TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS lessons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT,
                    lesson TEXT)''')
    # NEW: File cache table
    c.execute('''CREATE TABLE IF NOT EXISTS file_cache (
                    filename TEXT PRIMARY KEY,
                    file_hash TEXT,
                    content TEXT)''')
    conn.commit()
    conn.close()

def log_step(step, logic, thought, command, result):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO logs (timestamp, step, logic, thought, command, result) VALUES (?, ?, ?, ?, ?, ?)",
              (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), step, logic, thought, command, result))
    conn.commit()
    conn.close()

def search_memory(keyword):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT topic, lesson FROM lessons WHERE topic LIKE ? OR lesson LIKE ?", (f'%{keyword}%', f'%{keyword}%'))
    results = c.fetchall()
    conn.close()
    if not results:
        return f"No records found related to '{keyword}' in memory."
    return "FOUND PAST LESSONS:\n" + "\n".join([f"- Topic: {r[0]} | Solution: {r[1]}" for r in results])

def learn_new(topic, lesson):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO lessons (topic, lesson) VALUES (?, ?)", (topic, lesson))
    conn.commit()
    conn.close()
    return f"SUCCESS: Topic '{topic}' recorded into memory."

# NEW: Cache Functions
def get_file_cache(filename, current_hash):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT content FROM file_cache WHERE filename = ? AND file_hash = ?", (filename, current_hash))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def set_file_cache(filename, file_hash, content):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("REPLACE INTO file_cache (filename, file_hash, content) VALUES (?, ?, ?)", (filename, file_hash, content))
    conn.commit()
    conn.close()