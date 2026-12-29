# -*- coding: utf-8 -*-
import sqlite3, os, re
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='stem_pure_shell' AND f.active=1 AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
def body(s):
    s=IMG.sub("",s or "")
    return re.sub(u"[\s．。；,、/：:（）()【】\-—_=＋+×÷°%²³①-⑳_.|]","",s)
for r in rows:
    b=body(r["stem"])
    refs=IMG.findall((r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or ""))
    nd=os.path.join(MED,str(r["resource_id"])); nf=len(os.listdir(nd)) if os.path.isdir(nd) else -1
    ans=(r["answer"] or "").strip()
    print("#%d rid=%s [%s] 干体=%d refs=%d dir=%d A=%s"%(r["id"],r["resource_id"],r["qtype"],len(b),len(refs),nf,
        (ans or "")[:16].replace("\n"," ")))
con.close()
