# -*- coding: utf-8 -*-
"""最终口径：补回 / 净补 / 可抽池增量 / 四科剩余缺口"""
import sqlite3, sys, csv, os, collections
sys.stdout.reconfigure(encoding="utf-8")
E = r"E:\jin\netclass\data\export"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row

rows = list(csv.DictReader(open(os.path.join(E, "答案回填_明细.csv"), encoding="utf-8-sig")))
rids = sorted({int(r["rid"]) for r in rows})
c.execute("CREATE TEMP TABLE _bf(rid INTEGER PRIMARY KEY)")
c.executemany("INSERT OR IGNORE INTO _bf VALUES(?)", [(x,) for x in rids])
filled = sum(int(r["filled"] or 0) for r in rows)
rolled = 19
print("处理卷:", len(rids), "（明细行 %d）" % len(rows))
print("补回答案（含回滚前）:", filled, " 回滚错配:", rolled, " 净增:", filled - rolled)
print("有补回的卷:", sum(1 for r in rows if int(r["filled"] or 0) > 0))
print("状态升级 noanswer→parsed:", sum(1 for r in rows if r["status_before"] != r["status_after"]))

q = c.execute("""SELECT COUNT(*) t,
   SUM(has_answer=1) h,
   SUM(has_answer=1 AND pickable=1) hp
 FROM questions WHERE resource_id IN (SELECT rid FROM _bf)""").fetchone()
print("这些卷现况：题 %d / 有答案 %d / 可抽且有答案 %d" % (q["t"], q["h"], q["hp"]))

g = c.execute("""SELECT COUNT(*) t, SUM(has_answer=1) h, SUM(pickable=1) p,
   SUM(pickable=1 AND has_answer=1) ph FROM questions""").fetchone()
print("全库：题 %d / 有答案 %d / 可抽 %d / 可抽且有答案 %d" % (g["t"], g["h"], g["p"], g["ph"]))
print("（补前基线推算：有答案 %d / 可抽且有答案 %d）" % (g["h"] - (filled - rolled), g["ph"] - (filled - rolled)))

print()
print("四科剩余无答案（真正缺口）：")
for row in c.execute("""SELECT r.subject, COUNT(q.id) qn,
   SUM(CASE WHEN q.has_answer=0 THEN 1 ELSE 0 END) na,
   SUM(CASE WHEN q.has_answer=0 AND q.pickable=1 AND COALESCE(trim(r.stage),'')<>'高中' THEN 1 ELSE 0 END) na_pri
 FROM resources r JOIN questions q ON q.resource_id=r.id
 WHERE r.parse_status IN ('parsed','noanswer','visual') AND r.subject IN ('英语','语文','生物','地理')
 GROUP BY 1"""):
    print("  %s 题 %d / 无答案 %d / 其中小学初中且可抽 %d" % (row[0], row[1], row[2], row[3]))
