# -*- coding: utf-8 -*-
# D520-C 最终分档：纯骨架(实质残符<6) vs 残留步骤(>=6)
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
HAN=re.compile(r'[一-鿿]+')
METHOD=re.compile(r'证明|求解|计算|化简|根据|如图可得|由.{0,6}可知|代入|解得|原式|性质|定理|定义|公式|讨论|分析|判断|比较|利用|结合|可得|求出|展开|合并|因式分解|配方|平移|对称|相似|全等')
CONN=set("解由得故即设选∵∴的了在和中与把将对于则")
def residue(body):
    body=IMG.sub("",body)
    body=re.sub(r'[一-鿿\s，。；：、（）()【】．.·,;:!?！？△∠°°]','',body)
    return body
shell=[]; partial=[]
for r in rows:
    an=r["analysis"] or ""; body=IMG.sub("",an).strip()
    if len(body)<6: continue
    lines=[x.strip() for x in an.split("\n") if x.strip()]
    if len(lines)<3: continue
    L=sum(len(IMG.sub("",x).strip()) for x in lines); avg=L/len(lines)
    short=sum(1 for x in lines if len(IMG.sub("",x).strip())<=3); sr=short/len(lines)
    if not (avg<=5 and sr>=0.5): continue
    nimg=len(IMG.findall(an)); han="".join(HAN.findall(body))
    if len(han)>6 or METHOD.search(body) or nimg>1: continue
    res=residue(an)
    (shell if len(res)<6 else partial).append((r,len(res),han))
print("纯骨架(残符<6):",len(shell)," 残留步骤(>=6):",len(partial))
print("纯骨架题型:",dict(collections.Counter(r["qtype"] for r,_,_ in shell)))
random.seed(17)
for r,rh,ht in random.sample(shell,min(20,len(shell))):
    print("\n#%d [%s] 残符%d 中文:[%s] 答:[%s]"%(r["id"],r["qtype"],rh,ht,qa._nz(r["answer"])[:8]))
    print("  析:",(r["analysis"] or "").replace("\n"," ⏎ ")[:75])
con.close()
