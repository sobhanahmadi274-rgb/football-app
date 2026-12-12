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
    name: str = Field(..., min_length=3, description="اسم باید حداقل ۳ حرف باشد")
    phone: str = Field(..., min_length=11, max_length=11, pattern=r"^09\d{9}$", description="شماره باید ۱۱ رقم و با 09 شروع شود")

@app.get("/")
def home():
    return {"message": "سرور فوتبال آماده است!"}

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
        return {"message": f"ثبت‌نام {member.name} با موفقیت انجام شد"}
    except sqlite3.IntegrityError:
        return {"error": "این شماره قبلا ثبت‌نام کرده است"}

@app.post("/members/{phone}/ready")
def set_ready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 1 WHERE phone = ?", (phone,))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "آمادگی شما ثبت شد!"}
    return {"error": "شماره شما در سیستم نیست. ابتدا ثبت‌نام کنید"}

@app.post("/members/{phone}/unready")
def set_unready(phone: str):
    cursor.execute("UPDATE members SET is_ready = 0 WHERE phone = ?", (phone,))
    conn.commit()
    if cursor.rowcount > 0:
        return {"message": "شما از لیست خارج شدید"}
    return {"error": "شماره شما در سیستم نیست"}
