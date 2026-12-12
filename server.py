from fastapi import FastAPI
from pydantic import BaseModel, Field
import sqlite3

app = FastAPI()

conn = sqlite3.connect('football.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        is_ready INTEGER DEFAULT 0
    )
''')
conn.commit()

class Member(BaseModel):
    name: str = Field(..., min_length=3)
    phone: str = Field(..., min_length=11, max_length=11, pattern=r"^09\d{9}$")

@app.get("/")
def home():
    return {"message": "Server is alive!"}

@app.get("/members")
def get_members():
    cursor.execute("SELECT name, phone, is_ready FROM members")
    rows = cursor.fetchall()
    result = []
    for row in rows:
        result.append({"name": row[0], "phone": row[1], "is_ready": bool(row[2])})
    return {"members": result}

@app.post("/register")
def register_member(member: Member):
    try:
        cursor.execute("INSERT INTO members (name, phone, is_ready) VALUES (?, ?, 0)", (member.name, member.phone))
        conn.commit()
        return {"message": "Registered successfully"}
    except sqlite3.IntegrityError:
        return {"error": "Phone already registered"}

@app.post("/members/{phone}/ready")
def set_ready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 1 WHERE phone = ?", (phone,))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "Marked as ready"}
    return {"error": "Phone not found"}

@app.post("/members/{phone}/unready")
def set_unready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 0 WHERE phone = ?", (phone,))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "Marked as unready"}
    return {"error": "Phone not found"}
