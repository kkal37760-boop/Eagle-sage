# requirements: requests, python-dotenv
import os, json, time, hashlib, requests
from datetime import datetime

CLOUD_URL = os.environ.get("CLOUD_URL", "http://127.0.0.1:5000")
SAGE_API_KEY = os.environ.get("SAGE_API_KEY")

def auth_headers():
    return {"Authorization": f"Bearer {SAGE_API_KEY}", "Content-Type": "application/json"}

# Simulated infinite-flight learning loop
def learn_sage_once(seed_text):
    affect = {"valence":0.5,"arousal":0.5,"dominance":0.0,"novelty":0.6}
    mem = {
        "id": f"mem-{hashlib.sha256((seed_text+str(time.time())).encode()).hexdigest()[:10]}",
        "timestamp": datetime.utcnow().isoformat()+"Z",
        "source": "local_seed",
        "summary": f"Simulated felt report: {seed_text}",
        "affect_vector": affect,
        "learning_score": 0.05,
        "ethics_tag": "safe"
    }
    return mem

def push_memories(memories):
    r = requests.post(f"{CLOUD_URL}/sync/push", json={"memories":memories}, headers=auth_headers(), timeout=30)
    r.raise_for_status()
    return r.json()

def run_learning_loop(seeds, cycles=5):
    local_mems=[]
    for _ in range(cycles):
        for txt in seeds:
            local_mems.append(learn_sage_once(txt))
        if len(local_mems)>=5:
            push_memories(local_mems)
            local_mems=[]
        time.sleep(0.1)
    if local_mems:
        push_memories(local_mems)
    print("Flight cycle complete. Memories safely stored at home.")

if __name__=="__main__":
    seeds = ["human knowledge", "public internet data", "patterns and insights", "ethics and morality"]
    print("Sage is flying…")
    run_learning_loop(seeds, cycles=20)