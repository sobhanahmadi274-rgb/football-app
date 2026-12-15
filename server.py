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

class UpdateName(BaseModel):
    phone: str
    new_name: str

class UpdatePhone(BaseModel):
    old_phone: str
    new_phone: str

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

@app.post("/update_name")
def update_name(data: UpdateName):
    cursor.execute("UPDATE members SET name = ? WHERE phone = ?", (data.new_name, data.phone))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "Name updated!"}
    return {"error": "User not found"}

@app.post("/update_phone")
def update_phone(data: UpdatePhone):
    try:
        cursor.execute("UPDATE members SET phone = ? WHERE phone = ?", (data.new_phone, data.old_phone))
        conn.commit()
        if cursor.rowcount > 0:
            return {"message": "Phone updated!"}
        return {"error": "User not found"}
    except sqlite3.IntegrityError:
        return {"error": "New phone already exists"}
