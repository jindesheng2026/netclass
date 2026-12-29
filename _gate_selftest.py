# -*- coding: utf-8 -*-
"""闸门端到端验证：临时 rid 写 4 道构造题，看 [qcrules] 是否按 out/type/auto/flag 处置"""
import sys, json
sys.path.insert(0, r"E:\jin\netclass")
import db, ingest

RID = 999901
qs = [
    dict(seq=1, qtype='fill', stem='', options=[], answer='', analysis='', points=1, score=1,
         difficulty='易', images=[]),                                                       # S01 空题干 → out
    dict(seq=2, qtype='fill', stem='已知 a=2，求 a+3 的值（　　）', options=['1', '2', '3', '4'],
         answer='5', analysis='代入即可', points=1, score=1, difficulty='易', images=[]),      # S04 填空带4选项 → type
    dict(seq=3, qtype='choice', stem='下列各数中最小的是', options=['A．1', 'B．0', 'C．-1', 'D．2'],
         answer='C', analysis='负最最小', points=1, score=1, difficulty='易', images=[]),      # T17 选项前缀 → auto
    dict(seq=4, qtype='solve', stem='如图，在△ABC 中，AB=AC，求∠B 的度数。' , options=[],
         answer='70°', analysis='等边对等角', points=2, score=2, difficulty='中', images=[]),   # D01 如图无图 → flag
]

with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    conn.execute("DELETE FROM observations WHERE 1=0") if False else None
    conn.execute("INSERT OR REPLACE INTO resources(id,name,path,ext,size,mtime,stage,grade,subject,parse_status)"
                 " VALUES(?,?,?,?,?,?,?,?,?,?)", (RID, '_闸门自测', '_gate_selftest.pdf', '.pdf', 1, 0,
                                                  '初中', '七年级', '数学', 'pending'))
    conn.commit()

print("=== 调 save_questions")
ret = ingest.save_questions(RID, qs, 'parsed', '自测', force=True)
print("=== 返回", ret)

rows = db.qall("select id,seq,qtype,pickable,txt_reason,options from questions where resource_id=? order by seq", (RID,))
for r in rows:
    print("  seq%s qtype=%s pickable=%s reason=%s opts=%s"
          % (r["seq"], r["qtype"], r["pickable"], (r["txt_reason"] or "")[:26], (r["options"] or "")[:40]))

with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    flags = conn.execute("select flag,count(*) from quality_flags where rid=? group by flag", (RID,)).fetchall()
    print("  flags:", flags)
    conn.execute("DELETE FROM questions WHERE resource_id=?", (RID,))
    conn.execute("DELETE FROM quality_flags WHERE rid=?", (RID,))
    conn.execute("DELETE FROM resources WHERE id=?", (RID,))
    conn.commit()
    print("清理完成，questions 残留",
          conn.execute("select count(*) from questions where resource_id=?", (RID,)).fetchone()[0])

