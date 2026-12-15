from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3

app = FastAPI()

conn = sqlite3.connect('football.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, phone TEXT UNIQUE, is_ready INTEGER DEFAULT 0
    )
''')
conn.commit()

class Member(BaseModel):
    name: str
    phone: str

@app.get("/")
def home():
    return {"status": "ok"}

@app.post("/register")
def register(member: Member):
    try:
        cursor.execute("INSERT INTO members (name, phone, is_ready) VALUES (?, ?, 0)", (member.name, member.phone))
        conn.commit()
        return {"message": "Registered!"}
    except:
        return {"error": "Phone already exists"}

@app.get("/members")
def get_members():
    cursor.execute("SELECT name, phone, is_ready FROM members")
    rows = cursor.fetchall()
    result = []
    for row in rows:
        result.append({"name": row[0], "phone": row[1], "is_ready": bool(row[2])})
    return {"members": result}

@app.post("/members/{phone}/ready")
def set_ready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 1 WHERE phone = ?", (phone,))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "Ready!"}
    return {"error": "Not found"}

@app.post("/members/{phone}/unready")
def set_unready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 0 WHERE phone = ?", (phone,))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "Unready!"}
    return {"error": "Not found"}
