import json, os, re, sqlite3, secrets, hashlib, hmac, threading, urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from topics import TOPICS, CORE

ROOT = os.path.dirname(os.path.abspath(__file__))
# keep using an existing pre-rename database so accounts and projects survive
old = os.path.join(ROOT, "pakka.db")
DB = os.environ.get("SAMESCENE_DB") or os.environ.get("PAKKA_DB") or (old if os.path.exists(old) else os.path.join(ROOT, "samescene.db"))
db = sqlite3.connect(DB, check_same_thread=False)
db.executescript("""create table if not exists users(email text primary key,salt blob,hash blob);
create table if not exists sessions(token text primary key,email text);
create table if not exists projects(id integer primary key,owner text,token text unique,data text);""")
lock = threading.Lock()
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css"), "/logo.svg": ("logo.svg", "image/svg+xml")}

class Err(Exception):
    def __init__(self, code, status=400): self.code, self.status = code, status

def need(ok, code="bad", status=400):
    if not ok: raise Err(code, status)

def text(b, k, limit=2000):
    v = b.get(k); need(isinstance(v, str) and v.strip(), "empty"); return v.strip()[:limit]

def phash(pw, salt): return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200000)

def has(word, msg):
    # Latin words match whole words only; Devanagari matches as a substring
    return re.search((rf"\b{re.escape(word)}\b" if word.isascii() else re.escape(word)), msg, re.I)

def ai(msg):
    """Optional Gemini pass. A flag is kept only if its quote really is in the message."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key: return {}
    prompt = ('Return JSON only: a list of {"topic","quote"}. topic is one of %s. quote is copied exactly from the '
              'message and shows that the topic is mentioned but unclear.\nMessage: %s') % (list(TOPICS), msg)
    try:
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % os.environ.get("GEMINI_MODEL", "gemini-flash-latest"),
            json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}).encode(),
            {"Content-Type": "application/json", "x-goog-api-key": key})
        out = json.load(urllib.request.urlopen(req, timeout=15))["candidates"][0]["content"]["parts"][0]["text"]
        return {x["topic"]: x["quote"] for x in json.loads(out) if x.get("topic") in TOPICS and x.get("quote") and x["quote"] in msg}
    except Exception as e:
        print("Gemini skipped:", e); return {}

def detect(msg):
    found = {}
    for k, t in TOPICS.items():
        for w in t["words"]:
            m = has(w, msg)
            if m: found[k] = m.group(0); break
    return {**ai(msg), **found}

def new_item(k, quote):
    return {"topic": k, "quote": quote, "guess": None, "answer": None, "note": "", "final": None, "story": None}

def label(i):
    if i["story"] is False: return "conflicting"
    if i["final"] is not None: return "confirmed"
    if i["answer"] is not None: return "conflicting"
    return "assumed" if i["guess"] is not None else "missing"

def view(pid, token, d, client):
    items = []
    for i in d["items"]:
        x = dict(i, label=label(i), q=TOPICS[i["topic"]]["q"], options=TOPICS[i["topic"]]["o"])
        # the guess stays hidden from the client until they have answered everything
        if client and d["stage"] in ("draft", "locked"): x["guess"] = None; x["label"] = "missing"
        items.append(x)
    out = dict(d, id=pid, items=items)
    if not client: out["token"] = token
    return out

def choice(v): need(type(v) is int and 0 <= v <= 3, "choose"); return v

def act(d, a, b, client):
    s, items = d["stage"], d["items"]
    if a == "lock" and not client:
        need(s == "draft", "stage"); g = b.get("guesses"); need(isinstance(g, list) and len(g) == len(items), "choose")
        for i, v in zip(items, g): need(v in (0, 1, 2) and type(v) is int, "choose"); i["guess"] = v
        d["stage"] = "locked"
    elif a == "answer" and client:
        need(s == "locked", "stage"); ans = b.get("answers"); need(isinstance(ans, list) and len(ans) == len(items), "choose")
        for i, x in zip(items, ans):
            need(isinstance(x, dict), "choose"); i["answer"] = choice(x.get("v")); i["note"] = str(x.get("note", "")).strip()[:300]
            need(i["answer"] != 3 or i["note"], "note")
            if i["answer"] == i["guess"]: i["final"] = i["answer"]
        d["stage"] = "resolve"
    elif a == "resolve" and not client:
        need(s == "resolve", "stage"); n = b.get("index"); need(type(n) is int and 0 <= n < len(items))
        i = items[n]; v = choice(b.get("v")); need(v != 3 or i["note"], "note"); i["final"] = v; i["story"] = None
    elif a == "story" and client:
        need(s == "story", "stage"); r = b.get("ok"); need(isinstance(r, list) and len(r) == len(items) and all(type(v) is bool for v in r), "choose")
        for i, ok in zip(items, r):
            i["story"] = ok
            if not ok: i["final"] = None
        d["stage"] = "approve" if all(r) else "resolve"
    elif a == "approve" and not client:
        need(s == "approve", "stage"); d["stage"] = "approved"
    elif a == "change" and not client:
        need(s == "approved", "stage"); msg = text(b, "message"); known = {i["topic"] for i in items}
        d["changes"].append({"message": msg, "hits": [{"topic": k, "q": TOPICS[k]["q"], "inBrief": k in known} for k in detect(msg)]})
    else: raise Err("notfound", 404)
    if d["stage"] == "resolve" and all(i["final"] is not None for i in items): d["stage"] = "story"

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, status, body, kind="application/json"):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8"); self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p in FILES:
            f, kind = FILES[p]
            with open(os.path.join(ROOT, "static", f), "rb") as fh: return self.send(200, fh.read(), kind)
        self.api("GET")
    def do_POST(self): self.api("POST")
    def do_DELETE(self): self.api("DELETE")
    def api(self, m):
        try:
            b = {}
            n = int(self.headers.get("Content-Length") or 0)
            need(0 <= n <= 20000, "long", 413)
            if n:
                try: b = json.loads(self.rfile.read(n))
                except ValueError: raise Err("bad")
                need(isinstance(b, dict))
            with lock, db: self.send(200, self.route(m, self.path.split("?")[0].strip("/").split("/"), b))
        except Err as e: self.send(e.status, {"error": e.code})
        except Exception as e:
            print("Error:", repr(e)); self.send(500, {"error": "server"})
    def route(self, m, p, b):
        need(len(p) >= 2 and p[0] == "api", "notfound", 404); r = p[1]
        if r in ("register", "login") and m == "POST":
            email, pw = text(b, "email", 120).lower(), text(b, "password", 100)
            row = db.execute("select salt,hash from users where email=?", (email,)).fetchone()
            if r == "register":
                need(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email), "email"); need(len(pw) >= 8, "short"); need(not row, "exists")
                salt = secrets.token_bytes(16); db.execute("insert into users values(?,?,?)", (email, salt, phash(pw, salt)))
            else: need(row and hmac.compare_digest(row[1], phash(pw, row[0])), "wrong", 401)
            t = secrets.token_urlsafe(24); db.execute("insert into sessions values(?,?)", (t, email)); return {"session": t, "email": email}
        if r == "client" and len(p) >= 3:
            row = db.execute("select id,data from projects where token=?", (p[2],)).fetchone(); need(row, "notfound", 404)
            pid, d = row[0], json.loads(row[1])
            if m == "POST" and len(p) == 4: act(d, p[3], b, True); self.save(pid, d)
            return view(pid, p[2], d, True)
        t = (self.headers.get("Authorization") or "").replace("Bearer ", "")
        u = db.execute("select email from sessions where token=?", (t,)).fetchone(); need(u, "auth", 401); u = u[0]
        if r == "logout" and m == "POST": db.execute("delete from sessions where token=?", (t,)); return {}
        need(r == "projects", "notfound", 404)
        if len(p) == 2:
            if m == "POST":
                title, msg = text(b, "title", 80), text(b, "message"); found = detect(msg)
                keys = list(dict.fromkeys(list(found) + CORE))
                d = {"title": title, "message": msg, "stage": "draft", "items": [new_item(k, found.get(k, "")) for k in keys], "changes": []}
                c = db.execute("insert into projects(owner,token,data) values(?,?,?)", (u, secrets.token_urlsafe(16), json.dumps(d)))
                return {"id": c.lastrowid}
            return [{"id": i, **{k: json.loads(x)[k] for k in ("title", "message", "stage")}} for i, x in db.execute("select id,data from projects where owner=? order by id desc", (u,))]
        row = db.execute("select id,token,data from projects where id=? and owner=?", (p[2], u)).fetchone(); need(row, "notfound", 404)
        pid, tok, d = row[0], row[1], json.loads(row[2])
        if m == "DELETE": db.execute("delete from projects where id=?", (pid,)); return {}
        if m == "POST" and len(p) == 4: act(d, p[3], b, False); self.save(pid, d)
        return view(pid, tok, d, False)
    def save(self, pid, d): db.execute("update projects set data=? where id=?", (json.dumps(d), pid))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"SameScene is running at http://localhost:{port}")
    ThreadingHTTPServer((os.environ.get("HOST", "127.0.0.1"), port), H).serve_forever()
