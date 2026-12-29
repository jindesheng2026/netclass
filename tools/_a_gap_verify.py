import os, sys, json, sqlite3
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
a = json.load(open(r"data\_ans_gap_A.json", encoding="utf-8"))
ids = [x["id"] for x in a]
qm = ",".join("?" * len(ids))
r = c.execute("SELECT COUNT(*) n, SUM(pickable) p FROM questions WHERE id IN (%s)" % qm, ids).fetchone()
print("A 类摘池后：%d 题，仍在池 %s" % (r["n"], r["p"]))
r2 = c.execute("SELECT COUNT(*) n FROM questions WHERE cond_reason='答案不完整'").fetchone()
print("cond_reason=答案不完整:", r2["n"])
tot = c.execute("SELECT COUNT(*) FROM questions WHERE pickable=0").fetchone()[0]
print("全库 pickable=0:", tot)
print()
print("gap 字段样例:")
for x in a[:6]:
    print("  #%s gap=%r" % (x["id"], x["gap"]))
c.close()
