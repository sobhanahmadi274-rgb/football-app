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

@app.post("/members/{phone}/ready")
def set_ready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 1 WHERE phone = ?", (phone,))
    conn.commit()
    return {"message": "Ready!"}
