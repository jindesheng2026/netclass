import sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select resource_id, count(*) n from questions
                    where pickable=1 and resource_id in
                    (select distinct resource_id from questions where pickable=1 and score=8.0)
                    group by resource_id order by n desc""").fetchall()
big = [r for r in rows if r[1] > 40]
small = [r for r in rows if r[1] <= 40]
print("被A1改过的卷 %d，其中题数>40 的 %d 卷（占 %d 题）" % (len(rows), len(big), sum(r[1] for r in big)))
print("题数<=40 的 %d 卷（占 %d 题）" % (len(small), sum(r[1] for r in small)))
for r in small[:8]:
    nm = c.execute("select name,subject,grade from resources where id=?", (r[0],)).fetchone()
    print("  卷%-6d %3d题 %s" % (r[0], r[1], (nm[0] or '')[:36] if nm else ''))
