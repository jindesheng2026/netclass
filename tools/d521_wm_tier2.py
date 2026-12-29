# -*- coding: utf-8 -*-
import sqlite3, os, re, collections
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis,f.detail
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='watermark_banner' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:[^】]*】")
FIGWORD=re.compile(u"如图|下图|上图|图\s*\d|示意图|如图所示|看图|读图|图示|电路图|坐标系|直方图|统计图|扇形图|折线图|条形图|装置图|实物图|光路图|受力图|图中|由图|观察图|分类等级示意")
def media_files(rid):
    d=os.path.join(MED,str(rid))
    return os.listdir(d) if os.path.isdir(d) else []
A,B,C=[],[],[]
for r in rows:
    blob=" ".join([r["stem"] or "",r["answer"] or "",r["options"] or "",r["analysis"] or ""])
    refs=IMG.findall(blob); files=media_files(r["rid"])
    fw=bool(FIGWORD.search(r["stem"] or ""))
    if refs:
        A.append((r,len(refs),len(files)))
    elif fw:
        B.append((r,len(files)))
    else:
        C.append((r,len(files)))
print("A 题图在位(refs≥1):",len(A)," B 需图未绑定(refs=0+图引导词):",len(B)," C 纯文字题:",len(C))
print("\n--- C 纯文字（可清标）抽样 ---")
for r,nf in C[:12]:
    print("  #%d [%s] S=%s"%(r["id"],r["qtype"],(r["stem"] or "")[:50].replace("\n"," ")))
print("\n--- B 需图未绑定 抽样 ---")
for r,nf in B[:12]:
    print("  #%d files=%d S=%s"%(r["id"],nf,(r["stem"] or "")[:50].replace("\n"," ")))
print("\n--- A 在位 抽样 ---")
for r,nr,nf in A[:6]:
    print("  #%d refs=%d S=%s"%(r["id"],nr,(r["stem"] or "")[:45].replace("\n"," ")))
con.close()
