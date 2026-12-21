import json, re
from pathlib import Path
import requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware   # ← this import

app = FastAPI()

app.add_middleware(                                   # ← this whole block
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
STORE = Path("cookies.json")

def load(): return json.loads(STORE.read_text()) if STORE.exists() else {}
def save(d): STORE.write_text(json.dumps(d, indent=2))

def whoami(cookie: str) -> str | None:
    # Fetch a Hub page and read the roll number it shows (e.g. "B210359")
    r = requests.get("https://hub.rgukt.ac.in/hub/student/index",
                     headers={"Cookie": cookie, "User-Agent": "Mozilla/5.0"},
                     timeout=20)
    m = re.search(r"\b([A-Z]\d{6})\b", r.text)   # matches B210359 style IDs
    return m.group(1) if m else None

@app.post("/connect")
async def connect(req: Request):
    body = await req.json()
    cookie = body["cookie"]
    user_id = whoami(cookie)
    if not user_id:
        return {"ok": False, "error": "Invalid or expired session"}
    data = load(); data[user_id] = cookie; save(data)
    return {"ok": True, "user": user_id}

def cookie_for(user_id: str) -> str:
    data = load()
    if user_id not in data:
        raise ValueError(f"{user_id} not connected")
    return data[user_id]


def get_cookie(user_id: str | None = None) -> str:
    data = load()
    if not data:
        raise ValueError("Nobody connected yet - click Connect in the extension.")
    if user_id:
        return data[user_id]          # specific user (for later, multi-user)
    return next(iter(data.values()))  # just grab the only stored cookie (for now)