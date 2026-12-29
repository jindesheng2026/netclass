import sqlite3, collections, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")

print("== 1) cond_reason 分布（含'答案'的） ==")
for r in c.execute("""select cond_reason, count(*) from questions
  where cond_reason is not null and cond_reason<>'' group by 1 order by 2 desc limit 20"""):
    print("  %6d  %s" % (r[1], r[0]))

print("\n== 2) 答案字段为空但曾标 has_answer=1 ==")
print("  ", c.execute("select count(*) from questions where coalesce(has_answer,0)=1 and trim(coalesce(answer,''))=''").fetchone())

print("\n== 3) 尾悬空括号 5,493 条：按尾前 6 字聚类 top20 ==")
rows = c.execute("select id, stem, resource_id from questions").fetchall()
tail = [(qid, s, rid) for qid, s, rid in rows if s and s.rstrip().endswith(("（", "("))]
print("  实测条数", len(tail))
cnt = collections.Counter((s.rstrip()[:-1].strip()[-6:]) for _, s, _ in tail)
for k, v in cnt.most_common(20):
    print("  %5d  |…%s|" % (v, k))
print("  涉及卷数", len({rid for _, _, rid in tail}))

print("\n== 4) 纯「（ ）」空括号（题干中）统计 ==")
n = c.execute("select count(*) from questions where stem like '%（ ）%' or stem like '%()%'").fetchone()[0]
print("  ", n)
