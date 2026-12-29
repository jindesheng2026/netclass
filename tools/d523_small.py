# -*- coding: utf-8 -*-
import sqlite3, os, re, collections
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAGS=["stem_pure_shell","tail_relic_clean","img_head_unfixed","qtype_misjudge","stem_has_ans","stem_tail_open"]
for tag in TAGS:
    rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
    FROM quality_flags f JOIN questions q ON q.id=f.qid
    WHERE f.flag=? AND f.active=1 AND q.pickable=1 ORDER BY q.id""",(tag,)).fetchall()
    print("\n===== %s 共 %d ====="%(tag,len(rows)))
    for r in rows[:12]:
        refs=len(re.findall(r"【IMG:",(r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or "")+(r["options"] or "")))
        nd=os.path.join(MED,str(r["resource_id"])); nf=len(os.listdir(nd)) if os.path.isdir(nd) else -1
        print("  #%d rid=%s [%s] refs=%d dir=%d S=%s | A=%s"%(r["id"],r["resource_id"],r["qtype"],refs,nf,
            (r["stem"] or "")[:30].replace("\n"," "),(r["answer"] or "")[:12].replace("\n"," ")))
con.close()
