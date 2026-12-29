# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='watermark_banner' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
FIGWORD=re.compile(u"如图|下图|上图|图\s*\d|示意图|如图所示|看图|读图|图示|电路图|坐标系|直方图|统计图|扇形图|折线图|条形图|装置图|实物图|光路图|受力图|图中|由图|观察图|分类等级示意")
def files(rid):
    d=os.path.join(MED,str(rid)); return set(os.listdir(d)) if os.path.isdir(d) else set()
A_ok,A_miss,B,C=[],[],[],[]
for r in rows:
    blob=" ".join([r["stem"] or "",r["answer"] or "",r["options"] or "",r["analysis"] or ""])
    refs=IMG.findall(blob); fs=files(r["rid"]); fw=bool(FIGWORD.search(r["stem"] or ""))
    if refs:
        miss=[fn for fn in refs if fn not in fs]
        if miss: A_miss.append((r,refs,list(fs)[:3]))
        else: A_ok.append(r)
    elif fw: B.append(r)
    else: C.append(r)
print("A在位落地",len(A_ok)," A引用缺图",len(A_miss)," B需图未绑定",len(B)," C纯文字",len(C))
print("\n--- A缺图 refs 抽样 ---")
for r,refs,fs in A_miss[:10]: print("  #%d refs=%s fs=%s"%(r["id"],refs,fs))
con.close()
