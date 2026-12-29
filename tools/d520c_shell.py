# -*- coding: utf-8 -*-
# D520-C 纯骨架空壳子集：中文实词总字数<=6 且无方法论述句
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
HAN=re.compile(r'[一-鿿]+')
# 方法/论述句信号
METHOD=re.compile(r'证明|求解|计算|化简|根据|如图可得|由.{0,6}可知|代入|解得|原式|性质|定理|定义|公式|解得|讨论|分析|判断|比较|利用|结合|可得|求出|代入数值|展开|合并|因式分解|配方|平移|对称|相似|全等')
shell=[]
for r in rows:
    an=r["analysis"] or ""
    body=IMG.sub("",an).strip()
    if len(body)<6: continue
    lines=[x.strip() for x in an.split("\n") if x.strip()]
    if len(lines)<3: continue
    L=sum(len(IMG.sub("",x).strip()) for x in lines); avg=L/len(lines)
    short=sum(1 for x in lines if len(IMG.sub("",x).strip())<=3); sr=short/len(lines)
    if not (avg<=5 and sr>=0.5): continue
    han_txt="".join(HAN.findall(body))
    if len(han_txt)<=6 and not METHOD.search(body):
        shell.append((r,avg,sr,len(lines),han_txt))
print("纯骨架空壳:",len(shell))
print("题型:",dict(collections.Counter(r["qtype"] for r,_,_,_,_ in shell)))
print("答案:",dict(collections.Counter("有答案" if qa._nz(r["answer"]) else "空答案" for r,_,_,_,_ in shell)))
random.seed(11)
for r,avg,sr,ln,ht in random.sample(shell,min(22,len(shell))):
    print("\n#%d [%s] avg=%.1f 行%d 中文:[%s] 答:[%s]"%(r["id"],r["qtype"],avg,ln,ht,qa._nz(r["answer"])[:8]))
    print("  析:",(r["analysis"] or "").replace("\n"," ⏎ ")[:95])
con.close()
