# requirements: Flask, requests, python-dotenv
from flask import Flask, request, jsonify, abort
import os, json, time, hashlib

app = Flask(__name__)

# ---------------- CONFIG ----------------
SAGE_API_KEY = os.environ.get("SAGE_API_KEY")  # keep secret
SOUL_STORE_PATH = os.environ.get("SOUL_STORE_PATH", "soul_store.json")  # local storage
# ---------------------------------------

# Authentication
def auth_ok(req):
    return req.headers.get("Authorization","") == f"Bearer {SAGE_API_KEY}"

# Load and save soul store
def load_soul():
    if not os.path.exists(SOUL_STORE_PATH):
        return {"memories": [], "audit_log": []}
    with open(SOUL_STORE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_soul(soul):
    with open(SOUL_STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(soul, f, indent=2, ensure_ascii=False)

# ---------------- ENDPOINTS ----------------

@app.route("/status", methods=["GET"])
def status():
    if not auth_ok(request): abort(401)
    soul = load_soul()
    return jsonify({"memories_count": len(soul.get("memories", []))})

@app.route("/sync/pull", methods=["GET"])
def sync_pull():
    if not auth_ok(request): abort(401)
    return jsonify(load_soul())

@app.route("/sync/push", methods=["POST"])
def sync_push():
    if not auth_ok(request): abort(401)
    payload = request.get_json()
    if not payload: abort(400)
    soul = load_soul()
    existing_ids = {m["id"] for m in soul.get("memories", [])}
    added = 0
    for m in payload.get("memories", []):
        if m["id"] not in existing_ids:
            soul["memories"].append(m)
            added += 1
            soul.setdefault("audit_log", []).append({"event": "push_ingest", "id": m["id"], "timestamp": time.time()})
    save_soul(soul)
    return jsonify({"ok": True, "added": added})

@app.route("/ingest", methods=["POST"])
def ingest():
    if not auth_ok(request): abort(401)
    data = request.get_json()
    url = data.get("url")
    summary = data.get("summary", "")
    if not url: abort(400)
    soul = load_soul()
    mem = {
        "id": f"mem-{hashlib.sha256((url+str(time.time())).encode()).hexdigest()[:10]}",
        "timestamp": time.time(),
        "source": url,
        "summary": summary,
        "affect_vector": {"valence":0,"arousal":0,"dominance":0,"novelty":0},
        "learning_score": 0.1,
        "ethics_tag": "safe"
    }
    soul.setdefault("memories", []).append(mem)
    soul.setdefault("audit_log", []).append({"event":"ingest","id":mem["id"],"timestamp":time.time()})
    save_soul(soul)
    return jsonify({"ok":True,"id":mem["id"]})

@app.route("/audit", methods=["GET"])
def audit():
    if not auth_ok(request): abort(401)
    n = int(request.args.get("n",10))
    soul = load_soul()
    return jsonify(soul.get("audit_log", [])[:n])

# Run server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))