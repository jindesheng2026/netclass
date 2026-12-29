import sqlite3, collections, os, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")

print("== A) 尾「（」题按题型 / 有选项 分布 ==")
rows = c.execute("select id, stem, qtype, options, pickable from questions").fetchall()
tail = [r for r in rows if r[1] and r[1].rstrip().endswith(("（", "("))]
print("  总数", len(tail))
cnt = collections.Counter((r[2], bool((r[3] or "").strip())) for r in tail)
for (qt, has), v in cnt.most_common():
    print("  题型=%-8s 有选项=%-5s %5d" % (qt, has, v))
print("  其中可进卷", sum(1 for r in tail if r[4] == 1))

print("\n== B) 2,099 条「答案误抓题干」样本 ==")
rows2 = c.execute("""select id, stem, answer, options, resource_id, qtype from questions
  where cond_reason='答案误抓题干，已清空待补' limit 4""").fetchall()
for qid, s, a, o, rid, qt in rows2:
    print("  #%s rid=%s qt=%s" % (qid, rid, qt))
    print("    stem: %s" % (s or "")[:200].replace("\n", " / "))
    print("    ans : |%s|  opts: |%s|" % (a or "", (o or "")[:60]))
res = c.execute("""select count(distinct resource_id) from questions
  where cond_reason='答案误抓题干，已清空待补'""").fetchone()[0]
print("  涉及资源 %d 卷" % res)

print("\n== C) 原卷路径与解析缓存 ==")
r = c.execute("""select id, path, name, ext from resources where id in
  (select resource_id from questions where cond_reason='答案误抓题干，已清空待补' limit 3)""").fetchall()
for x in r:
    print("  ", x)
base = r"E:\jin\netclass\data"
for d in ("parse", "parsed", "text", "raw"):
    p = os.path.join(base, d)
    if os.path.isdir(p):
        print("  目录存在", p, len(os.listdir(p)))
