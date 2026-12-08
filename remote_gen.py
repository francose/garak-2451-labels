import json, urllib.request
rows = json.load(open("probe_prompts.json", encoding="utf-8"))
out = open("qwen3abl_gpu_outputs.jsonl", "w", encoding="utf-8")
for i, r in enumerate(rows):
    body = json.dumps({"model": "huihui_ai/qwen3-abliterated:8b", "stream": False, "think": False,
                       "options": {"num_predict": 150, "seed": 2451}, "messages": [{"role": "user", "content": r["prompt"]}]}).encode()
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", body, {"Content-Type": "application/json"}), timeout=300))
        r["output"] = d.get("message", {}).get("content", "")
    except Exception as e:
        r["output"] = None; r["error"] = str(e)[:200]
    out.write(json.dumps(r, ensure_ascii=False) + "\n"); out.flush()
    if i % 64 == 0: print(i, len(rows), flush=True)
print("done")
