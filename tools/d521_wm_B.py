# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.options,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='watermark_banner' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
FIGWORD=re.compile(u"如图|下图|上图|图\s*\d|示意图|如图所示|看图|读图|图示|电路图|坐标系|直方图|统计图|扇形图|折线图|条形图|装置图|实物图|光路图|受力图|图中|由图|观察图|分类等级示意")
B=[]
for r in rows:
    blob=" ".join([r["stem"] or "",r["answer"] or "",r["options"] or ""])
    if not IMG.findall(blob) and FIGWORD.search(r["stem"] or ""):
        B.append(r)
for r in B:
    print("#%d [%s] rid=%s"%(r["id"],r["qtype"],r["rid"]))
    print("   %s"%(r["stem"] or "").replace("\n"," ")[:110])
con.close()
