# -*- coding: utf-8 -*-
"""D232：43 卷「解析与题目错位」——整卷 analysis 置空 + cond_bad 标记"""
import csv, json, os, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row

rows = list(csv.DictReader(open(r"data\export\解析串题_整卷错位卷.csv", encoding="utf-8-sig")))
rids = sorted({int(r["卷id"]) for r in rows})
print("卷数 %d" % len(rids))

qs = c.execute("SELECT id, resource_id, seq, analysis, cond_bad, cond_reason, pickable "
               "FROM questions WHERE resource_id IN (%s)" % ",".join(map(str, rids))).fetchall()
print("涉及题 %d 道；其中有解析 %d 道；已 cond_bad %d 道；在池可抽 %d 道"
      % (len(qs), sum(1 for q in qs if (q["analysis"] or "").strip()),
         sum(1 for q in qs if q["cond_bad"] == 1), sum(1 for q in qs if q["pickable"] == 1)))

ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
bp = r"data\backup\解析错位整卷置空_%s.json" % ts
json.dump([dict(q) for q in qs], open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("备份 →", bp)

n = 0
for q in qs:
    c.execute("""UPDATE questions SET analysis='', cond_bad=1, cond_reason='解析与题目错位'
                 WHERE id=?""", (q["id"],))
    n += 1
c.commit()
print("已置空/标记 %d 道" % n)

chk = c.execute("""SELECT COUNT(*) FROM questions WHERE resource_id IN (%s)
                   AND COALESCE(analysis,'')<>''""" % ",".join(map(str, rids))).fetchone()[0]
print("复核：该 %d 卷仍有解析的题 %d 道（应为 0）" % (len(rids), chk))
print("cond_reason='解析与题目错位' 全库：%d 道"
      % c.execute("SELECT COUNT(*) FROM questions WHERE cond_reason='解析与题目错位'").fetchone()[0])
