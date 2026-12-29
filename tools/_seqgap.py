import os, sqlite3, collections
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT resource_id rid, COUNT(*) n, MIN(seq) mn, MAX(seq) mx FROM questions GROUP BY resource_id""").fetchall()
gap = [r for r in rows if r["n"] != r["mx"]]
print("总卷", len(rows), " 题数≠最大题号 的卷:", len(gap), " 题", sum(r["n"] for r in gap))
subj = collections.Counter()
for r in gap[:0]: pass
ids = [r["rid"] for r in gap]
for r in c.execute("SELECT id, subject FROM resources"):
    pass
q = c.execute("SELECT r.subject, COUNT(DISTINCT r.id) FROM resources r WHERE r.id IN (%s)" % ",".join(map(str, ids[:500])) )
print("样例 15 卷:")
for r in gap[:15]:
    res = c.execute("SELECT subject, name FROM resources WHERE id=?", (r["rid"],)).fetchone()
    print("  卷%d %s %s | 题%d 最大seq%d" % (r["rid"], res["subject"], res["name"][:34], r["n"], r["mx"]))
