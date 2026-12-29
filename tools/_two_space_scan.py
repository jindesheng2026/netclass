"""①类收尾统计 + ②类双空格明细导出"""
import sqlite3, os, csv, collections
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row

tot = c.execute("select count(*) from questions where cond_reason='答案误抓题干，已清空待补'").fetchone()[0]
blank = c.execute("""select count(*) from questions where cond_reason='答案误抓题干，已清空待补'
                     and trim(coalesce(answer,''))=''""").fetchone()[0]
print("① 该口径总量 %d，其中仍空 %d，已补 %d" % (tot, blank, tot - blank))
ext = c.execute("""select r.ext, count(*) n from questions q join resources r on q.resource_id=r.id
    where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''
    group by r.ext order by n desc""").fetchall()
print("  仍空按扩展名：", [(x[0], x[1]) for x in ext])
bh = c.execute("""select count(*) from questions where has_answer=1 and trim(coalesce(answer,''))=''""").fetchone()[0]
print("  has_answer 与空答案不一致：", bh)

# ② 双空格
rows = c.execute("""select q.id, q.resource_id, q.seq, q.qtype, q.stem, q.answer, r.name, r.ext, r.path
   from questions q join resources r on q.resource_id=r.id
   where q.stem like '%  %' and q.pickable=1""").fetchall()
print("\n② stem 双空格且 pickable=1：%d 条" % len(rows))
out = os.path.join(r"E:\jin\netclass\data\export", "双空格_待核_明细.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "resource_id", "seq", "qtype", "卷名", "ext", "stem", "answer"])
    for r in rows:
        w.writerow([r["id"], r["resource_id"], r["seq"], r["qtype"], r["name"], r["ext"],
                    (r["stem"] or "")[:400], (r["answer"] or "")[:200]])
print("  明细 ->", out)
print("  按卷 Top5：", collections.Counter(r["resource_id"] for r in rows).most_common(5))
print("  按扩展名：", collections.Counter(r["ext"] for r in rows).most_common())
for r in rows[:8]:
    s = r["stem"] or ""
    i = s.find("  ")
    print("  #%s seq=%s |%s| ←…→ |%s|" % (r["id"], r["seq"], s[max(0,i-25):i], s[i:i+30]))
