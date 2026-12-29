"""查：重解析后从 parsed 变 noanswer 的卷，到底哪一步丢了答案"""
import json, sqlite3, collections, os
ROOT = r"E:\jin\netclass"
rows = []
for line in open(os.path.join(ROOT, "data", "chem_bulk.jsonl"), encoding="utf-8"):
    try:
        d = json.loads(line)
    except Exception:
        continue
    if d.get("ph") == "3" and d.get("st") == "noanswer":
        rows.append(d)
print("phase3 里变 noanswer 的卷 %d" % len(rows))
print("题量分布：", collections.Counter(("0" if r["nq"] == 0 else "1-9" if r["nq"] < 10 else "10+")
                                        for r in rows).most_common())
for r in rows[:8]:
    print("  #%s 题%d 答案%d q%s | %s" % (r["rid"], r["nq"], r["nans"], r["q"], r["name"][:46]))
c = sqlite3.connect(os.path.join(ROOT, "data", "app.db")); c.row_factory = sqlite3.Row
print("\n抽 1 卷看题面有没有答案痕迹：")
rid = rows[0]["rid"] if rows else None
if rid:
    for q in c.execute("select seq, qtype, substr(stem,1,70) s, substr(coalesce(answer,''),1,40) a, has_answer from questions where resource_id=? order by seq limit 4", (rid,)):
        print("  seq%s %s ans=%s ha=%s | %s" % (q["seq"], q["qtype"], q["a"], q["has_answer"], q["s"].replace("\n", "⏎")))
