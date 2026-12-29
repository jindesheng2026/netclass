# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
IDS = [1896327,1893497,1703207,2194125,2155752,2194487,1930109]
for qid in IDS:
    r = con.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,images,pickable,has_answer FROM questions WHERE id=?", (qid,)).fetchone()
    if not r:
        print("#", qid, "NOT FOUND"); continue
    fl = con.execute("SELECT flag,sev,active,source FROM quality_flags WHERE qid=?", (qid,)).fetchall()
    ans = (r["answer"] or "").replace("\n", " ")
    ana = (r["analysis"] or "")
    print("=" * 100)
    print("#%d rid=%s seq=%s %s pick=%s has_ans=%s 解析=%d字" % (
        qid, r["resource_id"], r["seq"], r["qtype"], r["pickable"], r["has_answer"], len(ana or "")))
    print("  答案:", ans[:50])
    print("  flags:", [(x["flag"], x["sev"], x["active"]) for x in fl])
# 批次分布：rid 段
print("=" * 100)
print("本轮 rid:", sorted({r["resource_id"] for r in con.execute(
    "SELECT resource_id FROM questions WHERE id IN (%s)" % ",".join(map(str, IDS)))}))
con.close()
