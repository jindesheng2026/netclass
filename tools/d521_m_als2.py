# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='answer_lead_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
def med(rid):
    p=os.path.join(MED,str(rid)); return set(os.listdir(p)) if os.path.isdir(p) else set()
drop,hold=[],[]
for r in rows:
    refs=IMG.findall(r["stem"] or ""); fs=med(r["rid"]); miss=[x for x in refs if x not in fs]
    if refs and not miss: hold.append((r,"题干图在位"))
    elif refs and miss: hold.append((r,"refs缺图"))
    elif fs: hold.append((r,"rid有未引图"))
    else: drop.append(r)
print("图文双丢出池候选",len(drop)," 留档",len(hold))
for x in drop[:15]: print("  D #%d rid=%s [%s] %s"%(x["id"],x["rid"],x["qtype"],(x["stem"] or "")[:45].replace("\n"," ")))
con.close()
