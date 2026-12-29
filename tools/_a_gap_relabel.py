import os, sys, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
old = [x["id"] for x in json.load(open(r"data\_ans_gap_A.json", encoding="utf-8"))]
new = json.load(open(r"data\_ans_gap_A2.json", encoding="utf-8"))
qm = ",".join("?" * len(old))
bak = [dict(x) for x in c.execute("SELECT id, cond_bad, cond_reason, pickable FROM questions WHERE id IN (%s)" % qm, old)]
p = r"data/backup/A类判据修正_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("备份:", p)

c.execute("UPDATE questions SET cond_bad=0, cond_reason=NULL WHERE id IN (%s) AND cond_reason='答案不完整'" % qm, old)
qm2 = ",".join("?" * len(new))
c.execute("UPDATE questions SET cond_bad=1, cond_reason='答案不完整' WHERE id IN (%s)" % qm2, new)
c.commit()
print("已清旧标 %d、重标 %d" % (len(old), len(new)))
print("cond_reason=答案不完整 现有:", c.execute("SELECT COUNT(*) FROM questions WHERE cond_reason='答案不完整'").fetchone()[0])
c.close()
