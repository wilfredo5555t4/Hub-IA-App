from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json, os, pathlib, urllib.request, urllib.error

PORT = 8090
BASE_DIR = pathlib.Path.home() / "hub"

def load_all_envs():
    for p in [pathlib.Path.home()/".env", pathlib.Path.home()/"elite-engineering-ai/.env", pathlib.Path.home()/"sysner-workspace/app/.env"]:
        if p.exists():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

load_all_envs()
H = "https://"
PROVIDERS = {
    "sysner": {"url": "http://localhost:8088/api/chat", "env": None, "type": "sysner", "model": "gemini-3.5-flash-lite"},
    "groq":      {"url": H+"api"+chr(46)+"groq"+chr(46)+"com/openai/v1/chat/completions", "env": "GROQ_API_KEY",      "type": "openai",    "model": "llama-3.3-70b-versatile"},
    "openai":    {"url": H+"api"+chr(46)+"openai"+chr(46)+"com/v1/chat/completions",      "env": "OPENAI_API_KEY",    "type": "openai",    "model": "gpt-4o-mini"},
    "ollama":    {"url": "http://127"+chr(46)+"0"+chr(46)+"0"+chr(46)+"1:11434/v1/chat/completions","env": None,                "type": "openai",    "model": "qwen2.5:3b"},
    "gemini":    {"url": H+"generativelanguage"+chr(46)+"googleapis"+chr(46)+"com/v1beta/models", "env": "GEMINI_API_KEY", "type": "gemini", "model": "gemini-2.5-flash"},
    "anthropic": {"url": H+"api"+chr(46)+"anthropic"+chr(46)+"com/v1/messages",           "env": "ANTHROPIC_API_KEY", "type": "anthropic", "model": "claude-sonnet-4-5"},
}

class HubProxyHandler(BaseHTTPRequestHandler):
    def send_json(self, data, code=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)
    def do_OPTIONS(self): self.send_json({}, 204)
    def do_GET(self):
        if self.path == "/api/health":
            load_all_envs()
            return self.send_json({"ok": True, "providers": {k: bool(os.getenv(v["env"])) if v["env"] else True for k, v in PROVIDERS.items()}})
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((BASE_DIR / "index.html").read_bytes())
    def do_POST(self):
        if self.path != "/api/proxy": return self.send_json({"error": "Not found"}, 404)
        load_all_envs()
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8"))
        provider = body.get("provider") or body.get("prov") or "groq"
        messages = body.get("messages") or body.get("msgs") or []
        if body.get("sys") and not any(m.get("role") == "system" for m in messages):
            messages = [{"role": "system", "content": body["sys"]}] + messages
        p = PROVIDERS.get(provider)
        if not p: return self.send_json({"error": "Provider desconocido"}, 400)
        api_key = body.get("key") or (os.getenv(p["env"]) if p["env"] else "")
        if p["env"] and not api_key: return self.send_json({"error": f"Falta {p['env']} en .env"}, 503)
        try:
            if p["type"] == "openai":
                headers = {"Content-Type": "application/json", "User-Agent": "HubIA/2.1"}
                if api_key: headers["Authorization"] = f"Bearer {api_key}"
                req = urllib.request.Request(p["url"], data=json.dumps({"model": body.get("model") or p["model"], "messages": messages, "max_tokens": 1500}).encode("utf-8"), headers=headers)
                with urllib.request.urlopen(req, timeout=120) as r: return self.send_json(json.loads(r.read().decode("utf-8")), r.status)
            elif p["type"] == "sysner":
                sys_p = next((m.get("content", "") for m in messages if m.get("role") == "system"), "")
                u_msg = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "Hola")
                hist = [m for m in messages if m.get("role") != "system"][:-1]
                req = urllib.request.Request(
                    p["url"],
                    data=json.dumps({"message": u_msg, "history": hist, "projectName": "Hub-IA-Central"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.loads(r.read().decode("utf-8"))
                txt = data.get("reply") or data.get("text") or str(data)
                return self.send_json({"choices": [{"message": {"role": "assistant", "content": txt}}]})
            elif p["type"] == "gemini":
                url = f'{p["url"]}/{body.get("model") or p["model"]}:generateContent?key={api_key}'
                sys_p = next((m.get("content", "") for m in messages if m.get("role") == "system"), "")
                contents = [{"role": "model" if m.get("role") == "assistant" else "user", "parts": [{"text": m.get("content", "")}]} for m in messages if m.get("role") != "system"]
                gb = {"contents": contents}
                if sys_p: gb["systemInstruction"] = {"parts": [{"text": sys_p}]}
                req = urllib.request.Request(url, data=json.dumps(gb).encode("utf-8"), headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=120) as r: data = json.loads(r.read().decode("utf-8"))
                txt = "".join(part.get("text", "") for c in data.get("candidates", []) for part in c.get("content", {}).get("parts", []))
                return self.send_json({"choices": [{"message": {"role": "assistant", "content": txt}}]})
        except urllib.error.HTTPError as e: return self.send_json({"error": e.read().decode("utf-8", errors="replace")}, e.code)
        except Exception as e: return self.send_json({"error": str(e)}, 500)

ThreadingHTTPServer(("0.0.0.0", PORT), HubProxyHandler).serve_forever()
