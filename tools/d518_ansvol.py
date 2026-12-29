# -*- coding: utf-8 -*-
# D518 答案卷整卷误切识别 dry：文件名含答案/key，整卷答案解析空
import sys, os, re, sqlite3, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
NAMEKEY=re.compile(u'答案|参考答案|answer|answer_key|答案卷|解析版|教师版|答案版',re.I)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
by=collections.defaultdict(list)
for r in rows: by[r["resource_id"]].append(r)
meta={r[0]:r for r in con.execute("SELECT id,name,is_answer_key,parse_status,subject,grade,category FROM resources")}

ans_vol=[]; vol_ansseg=0
for rid,rs in by.items():
    m=meta.get(rid)
    if not m: continue
    name=m["name"] or ""
    t=len(rs)
    if t<3: continue
    ans=sum(1 for r in rs if nz(r["answer"]))
    anl=sum(1 for r in rs if len(nz(r["analysis"]))>=30)
    ansr=ans/t; anlr=anl/t
    if NAMEKEY.search(name) and ansr<=0.05 and anlr<=0.05:
        ans_vol.append((rid,t,ansr,anlr,m["is_answer_key"],name[:40],m["subject"]))

print("答案卷整卷(文件名含答案+整卷答案解析空):",len(ans_vol)," 题数:",sum(x[1] for x in ans_vol))
keyflag=sum(1 for x in ans_vol if x[4]==1)
print("其中已置 is_answer_key=1:",keyflag," 漏置:",len(ans_vol)-keyflag)
ans_vol.sort(key=lambda x:-x[1])
for x in ans_vol[:25]:
    print("  rid=%d 题=%d key=%s %s | %s"%(x[0],x[1],x[4],x[6],x[5]))
con.close()
