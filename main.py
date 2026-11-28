from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import json, os, hashlib

app = FastAPI()

def load(file, default):
    if not os.path.exists(file):
        return default
    try:
        with open(file) as f:
            return json.load(f)
    except:
        return default

def save(file, data):
    with open(file, "w") as f:
        json.dump(data, f)

def hash_pass(p):
    return hashlib.sha256(p.encode()).hexdigest()

class User(BaseModel):
    username: str
    password: str
class Expense(BaseModel):
    username: str
    name: str
    amount: float
class Budget(BaseModel):
    username: str
    total: float
class TimeGoal(BaseModel):
    username: str
    title: str
    end_date: str

@app.post("/api/signup")
def signup(u: User):
    users = load("users.json", {})
    if u.username in users:
        raise HTTPException(status_code=400, detail="User already exists - try Login")
    users[u.username] = hash_pass(u.password)
    save("users.json", users)
    save(f"budget_{u.username}.json", {"total": 0, "items": []})
    save(f"time_{u.username}.json", {"title": "December", "end_date": "2026-12-31"})
    return {"ok": True}

@app.post("/api/login")
def login(u: User):
    users = load("users.json", {})
    if users.get(u.username) != hash_pass(u.password):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    return {"ok": True, "username": u.username}

@app.post("/api/set-budget")
def set_budget(b: Budget):
    save(f"budget_{b.username}.json", {"total": b.total, "items": []})
    return {"ok": True}

@app.post("/api/add-expense")
def add_expense(e: Expense):
    data = load(f"budget_{e.username}.json", {"total": 0, "items": []})
    data["items"].append({"name": e.name, "amount": e.amount})
    save(f"budget_{e.username}.json", data)
    return {"ok": True}

@app.get("/api/budget/{username}")
def get_budget(username: str):
    return load(f"budget_{username}.json", {"total": 0, "items": []})

@app.post("/api/set-time")
def set_time(t: TimeGoal):
    save(f"time_{t.username}.json", {"title": t.title, "end_date": t.end_date})
    return {"ok": True}

@app.get("/api/time/{username}")
def get_time(username: str):
    return load(f"time_{username}.json", {"title": "December", "end_date": "2026-12-31"})

@app.get("/logo.png")
def logo():
    if os.path.exists("logo.png"):
        return FileResponse("logo.png")
    return {"ok": False}

@app.get("/")
def home():
    return FileResponse("index.html")