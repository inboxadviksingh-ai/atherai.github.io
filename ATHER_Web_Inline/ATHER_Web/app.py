from pathlib import Path
import sys
from threading import Lock
from flask import Flask, request, jsonify, send_from_directory

BASE = Path(__file__).resolve().parent
for directory in (BASE, BASE / "master", BASE / "web"):
    sys.path.insert(0, str(directory))
from response import get_response, memory, brain, knowledge, settings, set_paragraph_mode, set_typing_effect

app = Flask(__name__, static_folder="frontend", static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = 32768
lock = Lock()

@app.get("/")
def index():
    return send_from_directory(BASE / "frontend", "index.html")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message") if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip() or len(message) > 8000:
        return jsonify(error="Enter a message of 1–8000 characters."), 400
    with lock:
        result = get_response(message.strip())
    return jsonify(result)

@app.get("/api/status")
def status():
    with lock:
        return jsonify(brain=brain.status(), knowledge=knowledge.size(), settings=settings)

@app.get("/api/memory")
def recent():
    with lock:
        return jsonify(rows=memory.get_recent(50))

@app.post("/api/settings")
def update_settings():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict) or any(k not in ("paragraph", "typing_effect") or not isinstance(v, bool) for k,v in data.items()):
        return jsonify(error="Invalid settings"), 400
    with lock:
        if "paragraph" in data: set_paragraph_mode(data["paragraph"])
        if "typing_effect" in data: set_typing_effect(data["typing_effect"])
        return jsonify(settings)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=False)
