# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")

# 应用题经济/采购专属词
ECON=["单价","采购","成本","利润","售价","进货","元","个","件","台","袋","箱","千克","克","吨","方案","最低","最高","一共","买","卖","筐","桶","张","支","本","套","名","户"]
# 几何/函数结构词
GEO=["△","直线","坐标","解析式","函数","图象","图像","平行","垂直","证明","角","顶点","圆心","半径","图象上"]

def hit(text,words):
    return [w for w in words if w in text]

c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
rows=c.execute("""SELECT q.id,q.resource_id,r.subject,q.qtype,q.stem,q.answer,q.analysis
 FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.has_answer=1 AND q.qtype='solve' AND length(COALESCE(q.answer,''))>5""").fetchall()
print("可扫 solve 有答案:",len(rows))

out=r"E:\jin\netclass\data\export\答案错配候选_台账_20261216.csv"
A=[]; n=0
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["题id","卷id","学科","桶","题干词","答案解析经济词","题干(截)","答案(截)"])
    for qid,rid,subj,qt,stem,ans,ana in rows:
        stem=stem or ""; ans=ans or ""; ana=ana or ""
        sol=ans+" "+ana
        se=hit(stem,ECON); ae=hit(sol,ECON)
        sg=hit(stem,GEO); ag=hit(sol,GEO)
        bucket=None
        # A: 题干几何/函数，答案解析成段经济且题干不含经济词
        if sg and ae and not se and len(ae)>=3:
            bucket="A_几何题干_经济答案"
        # B: 题干应用题，答案解析几何且题干不含几何词
        elif se and ag and not sg and len(ag)>=2:
            bucket="B_应用题干_几何答案"
        if bucket:
            n+=1
            w.writerow([qid,rid,subj,bucket,"/".join(sg) or "/".join(se),"/".join(ae) or "/".join(ag),
                        stem[:60].replace("\n"," "),ans[:50].replace("\n"," ")])
            if bucket=="A_几何题干_经济答案": A.append((qid,rid,subj,stem[:50],ans[:40]))
print("候选:",n)
print("->",out)
c.close()
