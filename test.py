import os, json, threading, unittest, urllib.request, urllib.error
os.environ["SAMESCENE_DB"] = ":memory:"; os.environ.pop("GEMINI_API_KEY", None)
import app
srv = app.ThreadingHTTPServer(("127.0.0.1", 0), app.H); threading.Thread(target=srv.serve_forever, daemon=True).start()
def call(path, body=None, s="", method=None):
    req = urllib.request.Request(f"http://127.0.0.1:{srv.server_port}/api/{path}", None if body is None else json.dumps(body).encode(), {"Authorization": "Bearer " + s}, method=method)
    try: r = urllib.request.urlopen(req); return r.status, json.load(r)
    except urllib.error.HTTPError as e: return e.code, json.load(e)
class Flow(unittest.TestCase):
    def test_flow(self):
        s = call("register", {"email": "a@b.co", "password": "password1"})[1]["session"]
        self.assertEqual(call("login", {"email": "a@b.co", "password": "nope"})[0], 401)
        pid = call("projects", {"title": "Cakes", "message": "Bas ek simple website chahiye, online order"}, s)[1]["id"]
        u = f"projects/{pid}"; p = call(u, s=s)[1]; n = len(p["items"]); c = "client/" + p["token"]
        self.assertEqual(call(u + "/lock", {"guesses": [2] * n}, s)[0], 200)
        self.assertTrue(all(i["guess"] is None for i in call(c)[1]["items"]))
        a = [{"v": 0}] + [{"v": 2}] * (n - 1)
        self.assertEqual(call(c + "/answer", {"answers": a})[1]["stage"], "resolve")
        fix = lambda: call(u + "/resolve", {"index": 0, "v": 0}, s)[1]["stage"]
        self.assertEqual(fix(), "story")
        self.assertEqual(call(c + "/story", {"ok": [False] + [True] * (n - 1)})[1]["stage"], "resolve")
        self.assertEqual(fix(), "story")
        self.assertEqual(call(c + "/story", {"ok": [True] * n})[1]["stage"], "approve")
        self.assertEqual(call(u + "/approve", {}, s)[1]["stage"], "approved")
        hit = call(u + "/change", {"message": "add UPI payment"}, s)[1]["changes"][0]["hits"][0]
        self.assertFalse(hit["inBrief"])
        other = call("register", {"email": "c@d.co", "password": "password1"})[1]["session"]
        self.assertEqual(call(u, s=other)[0], 404)
        self.assertEqual(call(u, s=s, method="DELETE")[0], 200)
unittest.main()
