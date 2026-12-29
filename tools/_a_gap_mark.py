import os, sys, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
a = json.load(open(r"data\_ans_gap_A.json", encoding="utf-8"))
ids = [x["id"] for x in a]
print("A 类清单", len(ids))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
qmarks = ",".join("?" * len(ids))
pre = c.execute("SELECT COUNT(*) n, SUM(pickable) p FROM questions WHERE id IN (%s)" % qmarks, ids).fetchone()
print("摘池前：%d 题，其中在池 %s" % (pre["n"], pre["p"]))
bak = [dict(x) for x in c.execute("SELECT id, cond_bad, cond_reason, pickable FROM questions WHERE id IN (%s)" % qmarks, ids)]
c.execute("UPDATE questions SET cond_bad=1, cond_reason='答案不完整' WHERE id IN (%s)" % qmarks, ids)
c.commit()
p = r"data/backup/A类答案不完整_摘池_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
print("已标 cond_bad=1，备份:", p)
c.close()
