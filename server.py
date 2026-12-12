import base64, os, secrets, time
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel
from core import CLIENTS, clean, db, log
from graphs import meeting_graph, ask_graph
from actions import make_ics, send_email
from gcal import add_events, create_meet
from transcribe import transcribe

app = FastAPI()

@app.middleware("http")
async def require_password(request: Request, call_next):
    pw = os.getenv("APP_PASSWORD")  # not set = no password (local use)
    if pw and request.url.path != "/health":
        sent, ok = request.headers.get("authorization", ""), False
        if sent.startswith("Basic "):
            try:
                ok = secrets.compare_digest(base64.b64decode(sent[6:]).decode().partition(":")[2], pw)
            except Exception:
                ok = False
        if not ok:
            return Response("Password required", 401, headers={"WWW-Authenticate": 'Basic realm="Meet2Work"'})
    return await call_next(request)

@app.get("/health")
def health():
    return {"ok": True}

class Meeting(BaseModel):
    client: str
    date: str
    transcript: str

class Approval(BaseModel):
    client: str
    tasks: list[dict]
    email: str = ""

class Question(BaseModel):
    client: str
    question: str

def team(client):
    if client not in CLIENTS:
        raise HTTPException(400, "Unknown client")
    return CLIENTS[client]

def run(graph, data):
    try:
        return graph.invoke(data)
    except Exception as e:
        log("graph", 0, 0, str(e))
        raise HTTPException(500, str(e))

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/clients")
def clients():
    return CLIENTS

@app.post("/api/extract")
def do_extract(m: Meeting):
    return {"items": run(meeting_graph, {**m.model_dump(), "team": team(m.client)})["items"]}

@app.post("/api/meet")
def new_meet():
    try:
        return {"url": create_meet()}
    except Exception as e:
        log("meet", 0, 0, str(e))
        raise HTTPException(500, f"Could not create a Meet: {type(e).__name__}")

@app.post("/api/ask")
def ask(q: Question):
    team(q.client)
    r = run(ask_graph, q.model_dump())
    return {"answer": r["answer"], "sources": r["sources"]}

@app.post("/api/execute")
def execute(a: Approval):
    tasks = clean(a.tasks, team(a.client))
    if not tasks:
        raise HTTPException(400, "Nothing approved")
    with db() as con:
        con.executemany("INSERT INTO tasks VALUES(?,?,?,?)",
                        [(a.client, t["task"], t["owner"], t["due"]) for t in tasks])
    message = f"Saved {len(tasks)} task(s)."
    if a.email:
        start = time.time()
        try:
            send_email(a.email, tasks)
            log("email", 1, time.time() - start)
            message += " Email sent."
        except Exception as e:
            log("email", 0, time.time() - start, type(e).__name__)
            message += f" Email failed: {type(e).__name__}."
    ics = make_ics(tasks) if any(t["due"] for t in tasks) else ""
    if ics:
        start = time.time()
        try:
            message += f" Added {add_events(tasks)} event(s) to Google Calendar."
            log("calendar", 1, time.time() - start)
            ics = ""
        except Exception as e:
            log("calendar", 0, time.time() - start, str(e))
            message += f" Google Calendar failed: {type(e).__name__}. Use the file instead."
    return {"message": message, "ics": ics}

@app.post("/api/transcribe")
async def do_transcribe(client: str, request: Request):
    if request.headers.get("content-type") != "audio/wav":
        raise HTTPException(415, "Expected WAV audio")
    names, wav, start = team(client), await request.body(), time.time()
    try:
        text = await run_in_threadpool(transcribe, wav, names)
    except Exception as e:
        log("transcribe", 0, time.time() - start, str(e))
        raise HTTPException(500, str(e))
    log("transcribe", 1, time.time() - start)
    return {"text": text}
