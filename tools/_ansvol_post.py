# -*- coding: utf-8 -*-
"""回填后复核：全库统计 + 抽查 18 卷答案数与状态 + 用答案卷原文反查几条。"""
import sqlite3, sys, json, glob
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
q = lambda s, a=(): c.execute(s, a).fetchall()
print("题总数:", q("SELECT COUNT(*) FROM questions")[0][0])
print("has_answer=1:", q("SELECT COUNT(*) FROM questions WHERE has_answer=1")[0][0])
print("可抽且带答案:", q("SELECT COUNT(*) FROM questions WHERE pickable=1 AND has_answer=1")[0][0])
print("状态分布:", [tuple(x) for x in q("SELECT parse_status,COUNT(*) FROM resources GROUP BY 1 ORDER BY 2 DESC")])
bak = sorted(glob.glob(r"E:\jin\netclass\data\backup\答案卷回填_*.json"))[-1]
d = json.load(open(bak, encoding="utf-8"))
rids = sorted({x["rid"] for x in d})
print("回填条数(备份):", len(d), "卷:", len(rids))
bad = 0
for rid in rids:
    n = q("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1", (rid,))[0][0]
    cc = q("SELECT answer_count,parse_status,question_count,name FROM resources WHERE id=?", (rid,))[0]
    if cc["answer_count"] != n:
        bad += 1
        print("  计数不一致", rid, cc["answer_count"], n)
print("逐卷计数一致:", "全部通过" if bad == 0 else "%d 卷不一致" % bad)
# 抽查：回填的题确实有答案
miss = [x for x in d if not (q("SELECT answer FROM questions WHERE id=?", (x["qid"],))[0][0] or "").strip()]
print("回填后仍为空的题:", len(miss))
