# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')
DEP=re.compile(r'如图|图中|下图|上图|图①|图②|图③|图1|图2|图3|题图|示意|曲线如图|装置如图|所示的图|看图|读图')
rows=con.execute("""SELECT f.qid,f.detail,q.resource_id,q.stem,q.options,q.qtype,q.answer,q.analysis
 FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
 WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
only_no=[r for r in rows if r["detail"].startswith("banner_only") and not IMG.search(r["stem"] or "")]
dep=[]; plain=[]
for r in only_no:
    (dep if DEP.search(r["stem"] or "") else plain).append(r)
print("only/noIMG 合计:",len(only_no)," 依赖图词:",len(dep)," 纯文字:",len(plain))
print("\n-- 纯文字样例（误标，可解除）--")
for r in plain[:15]:
    print("  #%d rid=%s [%s] %s"%(r["qid"],r["resource_id"],r["qtype"],(r["stem"] or "")[:60].replace("\n"," ")))
print("\n-- 依赖图样例（缺图死路）--")
for r in dep[:15]:
    print("  #%d rid=%s [%s] %s"%(r["qid"],r["resource_id"],r["qtype"],(r["stem"] or "")[:60].replace("\n"," ")))
con.close()
