import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
pat = re.compile(r"[(（]\s*([1-9])\s*[)）]\s*(?=[(（]\s*[1-9]\s*[)）]|\Z)")
rows = c.execute("SELECT id, resource_id, answer, analysis, qtype, pickable FROM questions WHERE has_answer=1 AND answer IS NOT NULL AND answer<>''").fetchall()
A, B = [], []
for r in rows:
    a = r["answer"]
    ms = list(pat.finditer(a))
    if not ms:
        continue
    gap = None
    for i, x in enumerate(ms):
        seg_end = ms[i+1].start() if i+1 < len(ms) else len(a)
        seg = a[x.end():seg_end].strip(" \t\r\n;；,，。")
        if not seg:
            gap = x.group(0); break
    if not gap:
        continue
    if len((r["analysis"] or "").strip()) >= 40:
        A.append((r["id"], r["resource_id"], r["pickable"], a.strip()[:80], gap))
    else:
        B.append((r["id"], r["resource_id"]))
print("A 类（答案空档 + 解析非空）：%d 题 / %d 卷" % (len(A), len(set(x[1] for x in A))))
print("B 类（答案空档 + 解析空/过短）：%d 题" % len(B))
print("A 类在池题:", sum(1 for x in A if x[2] == 1))
print()
for x in A[:30]:
    print("#%-8s 卷%-8s 在池%d %-6s | %s" % (x[0], x[1], x[2], x[4], x[3].replace("\n", " ")))
import json
json.dump([{"id": x[0], "rid": x[1], "gap": x[4]} for x in A], open(r"data/_ans_gap_A.json", "w", encoding="utf-8"), ensure_ascii=False)
print("\n保存 data/_ans_gap_A.json")
