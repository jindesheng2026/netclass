# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime, re
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); MED=os.path.join(ROOT,"data","media")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
IDS=[224570,224589,224598]
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
ASK=re.compile(u"求|问|计算|化简|选择|填空|判断|如图|已知|下列|多少|为什么|画出|比较|解方程|求证|证明|列式|看图|读表|根据材料|阅读下文|短文|对话|听录音|填序号|正确的是|错误的是|图中|表中|实验|探究|怎样|哪几|几点|求出")
IMG=re.compile(u"【IMG:([^】]*)】")
for q in IDS:
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    if not d: print("#%d 不存在"%q); continue
    ans=con.execute("SELECT COUNT(*) c FROM answers WHERE question_id=?",(q,)).fetchone()["c"]
    g=con.execute("SELECT COUNT(*) c FROM golden_truth WHERE qid=?",(q,)).fetchone()["c"]
    refs=IMG.findall(d["stem"] or "")+IMG.findall(d["answer"] or "")+IMG.findall(d["analysis"] or "")
    nd=os.path.join(MED,str(d["resource_id"])); nf=len(os.listdir(nd)) if os.path.isdir(nd) else -1
    ask=bool(ASK.search(d["stem"] or ""))
    empty=not(d["answer"] or "").strip() and not(d["analysis"] or "").strip() and (d["options"] or "[]") in ("[]","","null")
    print("#%d pick=%d ans_bind=%d golden=%d refs=%d dir=%d ask=%s empty=%s"%(q,d["pickable"],ans,g,len(refs),nf,ask,empty))
    print("   S:",repr(d["stem"]))
con.close()
