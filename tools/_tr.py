import json, os
p = r"C:\Users\Lenovo\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.sessions\38456577886446850\agents\m_0cwGrSZG6lW\system\trajectory.jsonl"
print("exists", os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0)
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
print("lines", len(lines))
out = []
for ln in lines:
    try: d = json.loads(ln)
    except Exception: continue
    t = json.dumps(d, ensure_ascii=False)
    if '"assistant"' in t and ("1、" in t or "1." in t or "第1" in t):
        out.append(t)
print("hits", len(out))
for t in out[-3:]:
    print("=" * 80)
    print(t[:4000])
