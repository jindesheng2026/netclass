import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
pat = re.compile(r"[(（]\s*([1-9])\s*[)）]\s*(?=[(（]\s*[1-9]\s*[)）]|\Z)")
rows = c.execute("SELECT id, resource_id, answer, analysis FROM questions WHERE has_answer=1 AND answer IS NOT NULL AND answer<>''").fetchall()
hit = []
for r in rows:
    a = r["answer"]
    m = pat.findall(a)
    if not m:
        continue
    # 该小问后面确实是空的（下一小问或结束前无内容）
    ms = list(pat.finditer(a))
    for i, x in enumerate(ms):
        seg_end = ms[i+1].start() if i+1 < len(ms) else len(a)
        seg = a[x.end():seg_end].strip(" \t\r\n;；,，。")
        if not seg:
            hit.append((r["id"], r["resource_id"], a.strip()[:90], x.group(0)))
            break
print("答案小问空档：%d 题" % len(hit))
from collections import Counter
print("涉及卷数:", len(set(h[1] for h in hit)))
for h in hit[:25]:
    print("#%-8s 卷%-8s %-8s | %s" % (h[0], h[1], h[3], h[2].replace("\n", " ")))
print()
print("--- 解析里是否给出了该小问的结论（抽查 25 条） ---")
for h in hit[:12]:
    r = c.execute("SELECT analysis FROM questions WHERE id=?", (h[0],)).fetchone()
    print("#%s: 解析长度 %d | 前 60 字: %s" % (h[0], len(r["analysis"] or ""), (r["analysis"] or "").replace("\n", " ")[:60]))
