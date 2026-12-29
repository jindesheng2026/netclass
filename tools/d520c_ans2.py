# -*- coding: utf-8 -*-
# D520-C 修正分档：闭合答案图不算残片；断头/空/水印/暂无才算坏答案
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE; HAN=re.compile(r'[一-鿿]+')
METHOD=re.compile(r'证明|求解|计算|化简|根据|如图可得|由.{0,6}可知|代入|解得|原式|性质|定理|定义|公式|讨论|分析|判断|比较|利用|结合|可得|求出|展开|合并|因式分解|配方|平移|对称|相似|全等')
def residue(b):
    b=IMG.sub("",b); return re.sub(r'[一-鿿\s，。；：、（）()【】．.·,;:!?！？△∠°°]','',b)
def ans_kind(a):
    a=(a or "").strip()
    if not a: return "空"
    if "【IMG:" in IMG.sub("",a): return "断头IMG"
    if IMG.search(a): return "闭合图"
    if re.search(r'学而思|培优|Zxxk|学科网|21cnj|暂无',a): return "水印/占位"
    if re.fullmatch(r'[A-D]{1,4}',a): return "正常字母"
    if len(a)<=2 and not re.search(r'[一-鿿]',a): return "短残片"
    return "正常"
shell=[]
for r in rows:
    an=r["analysis"] or ""; body=IMG.sub("",an).strip()
    if len(body)<6: continue
    lines=[x.strip() for x in an.split("\n") if x.strip()]
    if len(lines)<3: continue
    L=sum(len(IMG.sub("",x).strip()) for x in lines); avg=L/len(lines)
    short=sum(1 for x in lines if len(IMG.sub("",x).strip())<=3); sr=short/len(lines)
    if not (avg<=5 and sr>=0.5): continue
    nimg=len(IMG.findall(an)); han="".join(HAN.findall(body))
    if len(han)>6 or METHOD.search(body) or nimg>1 or len(residue(an))>=6: continue
    shell.append(r)
c=collections.Counter(ans_kind(r["answer"]) for r in shell)
print("纯骨架解析:",len(shell),dict(c))
random.seed(9)
bad=[r for r in shell if ans_kind(r["answer"]) in ("空","断头IMG","水印/占位","短残片")]
print("其中答案真坏:",len(bad))
for r in random.sample(bad,min(20,len(bad))):
    print("\n#%d [%s] %s 答:[%s]"%(r["id"],r["qtype"],ans_kind(r["answer"]),qa._nz(r["answer"])[:22]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:42])
con.close()
