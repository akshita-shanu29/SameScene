# Entry point for WSGI hosts such as PythonAnywhere. Reuses the logic in app.py unchanged.
import json, os
from app import H, Err, need, lock, db, ROOT, FILES

def application(env, start):
    def send(status, body, kind="application/json"):
        start(f"{status} OK" if status == 200 else f"{status} Error", [("Content-Type", kind + "; charset=utf-8"),
              ("Content-Length", str(len(body))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff")])
        return [body]
    m, path = env["REQUEST_METHOD"], env.get("PATH_INFO", "/")
    if m == "GET" and path in FILES:
        f, kind = FILES[path]
        with open(os.path.join(ROOT, "static", f), "rb") as fh: return send(200, fh.read(), kind)
    try:
        b, n = {}, int(env.get("CONTENT_LENGTH") or 0)
        need(0 <= n <= 20000, "long", 413)
        if n:
            try: b = json.loads(env["wsgi.input"].read(n))
            except ValueError: raise Err("bad")
            need(isinstance(b, dict))
        h = H.__new__(H)
        h.headers = {"Authorization": env.get("HTTP_AUTHORIZATION", "")}
        with lock, db: out = h.route(m, path.strip("/").split("/"), b)
        return send(200, json.dumps(out).encode())
    except Err as e: return send(e.status, json.dumps({"error": e.code}).encode())
    except Exception as e:
        print("Error:", repr(e)); return send(500, b'{"error": "server"}')
