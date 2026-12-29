# -*- coding: utf-8 -*-
"""T10 扩字段后全库出池（FFFD 无法修，只能不进池）"""
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db, qc_rules as q

APPLY = "--apply" in sys.argv
rows = db.qall("select id,resource_id,stem,options,answer,analysis from questions where pickable=1 and "
               "(stem like '%\ufffd%' or options like '%\ufffd%' or answer like '%\ufffd%' or analysis like '%\ufffd%')")
hit = [r for r in rows if q.t10_fffd(r, {})[0]]
print("池内命中", len(hit), "/ 候选", len(rows))
from collections import Counter
c = Counter()
for r in hit:
    for f in ("stem", "options", "answer", "analysis"):
        if "\ufffd" in (r[f] or ""):
            c[f] += 1
print("按字段", dict(c))
if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _qc_T10_bak")
        conn.execute("create table _qc_T10_bak as select id,resource_id,stem,options,answer,analysis,pickable from questions where id in (%s)"
                     % ",".join(str(r["id"]) for r in hit))
        conn.executemany("UPDATE questions SET pickable=0, txt_bad=1, txt_reason=? WHERE id=?",
                         [("统一质检 T10：字符乱码 FFFD（字形无法还原）", r["id"]) for r in hit])
        conn.commit()
        left = conn.execute("select count(*) from questions where pickable=1 and "
                            "(stem like '%\ufffd%' or options like '%\ufffd%' or answer like '%\ufffd%' or analysis like '%\ufffd%')").fetchone()[0]
        print("已出池 %d，池内残留候选 %d，备份 _qc_T10_bak" % (len(hit), left))
else:
    print("dry（加 --apply）")
