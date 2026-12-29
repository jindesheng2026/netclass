# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='watermark_banner' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
FIGWORD=re.compile(u"如图|下图|上图|图\s*\d|示意图|如图所示|看图|读图|图示|电路图|坐标系|直方图|统计图|扇形图|折线图|条形图|装置图|实物图|光路图|受力图|图中|由图|观察图|分类等级示意|装置|如下表|表中|实验步骤")
RELIC=re.compile(u"学校|班级|学号|姓名|考号|考场|座位号|密封|装订线|答题卡|涂黑|涂改|满分\s*\d|分钟训练|课中强化|课后|巩固训练|能力提升|变式训练")
def files(rid):
    d=os.path.join(MED,str(rid)); return set(os.listdir(d)) if os.path.isdir(d) else set()
clean,hold=[],[]
for r in rows:
    blob=" ".join([r["stem"] or "",r["answer"] or "",r["options"] or "",r["analysis"] or ""])
    refs=IMG.findall(blob); fs=files(r["rid"]); fw=bool(FIGWORD.search(r["stem"] or ""))
    tail=(r["stem"] or "")[-60:]
    relic=bool(RELIC.search(tail))
    if refs:
        miss=[fn for fn in refs if fn not in fs]
        if miss or relic: hold.append((r,"refs缺/残文"))
        else: clean.append(r)
    elif fw or relic: hold.append((r,"需图/残文"))
    else: clean.append(r)
print("可清标",len(clean)," 留档",len(hold))
print("\n--- C纯文字候选 ---")
for r in clean:
    blob=" ".join([r["stem"] or "",r["answer"] or "",r["options"] or "",r["analysis"] or ""])
    if not IMG.findall(blob):
        print("  #%d [%s] S=%s"%(r["id"],r["qtype"],(r["stem"] or "")[:55].replace("\n"," ")))
for r,tag in hold[:10]: print("  HOLD #%d [%s] %s S=%s"%(r["id"],r["qtype"],tag,(r["stem"] or "")[:40].replace("\n"," ")))
con.close()
