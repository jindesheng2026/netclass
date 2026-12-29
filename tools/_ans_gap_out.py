import os, sys, re, json, csv, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
A = json.load(open(r"data/_ans_gap_A.json", encoding="utf-8"))
out = r"data/export/答案小问空档_A类_20261208.csv"
os.makedirs(r"data/export", exist_ok=True)
n = 0
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["题号", "卷号", "缺的小问", "在池", "答案原文", "解析长度", "解析开头"])
    for x in A:
        r = c.execute("SELECT id, resource_id, answer, analysis, pickable FROM questions WHERE id=?", (x["id"],)).fetchone()
        if not r:
            continue
        w.writerow([r["id"], r["resource_id"], x["gap"], r["pickable"], (r["answer"] or "").replace("\n", "⏎")[:160],
                    len((r["analysis"] or "").strip()), (r["analysis"] or "").replace("\n", " ")[:80]])
        n += 1
print("导出 %d 行 -> %s" % (n, out))
