# -*- coding: utf-8 -*-
# D518 解析尾部吞入后续题组族 收紧复扫 dry
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
GRP=re.compile(r'(练习\s*[一二三四五六七八九十\d]|巩固训练|能力提升|知识点\s*[一二三四五六七八九十\d]|题型\s*[一二三四五六七八九十\d]|例题[：:]?|变式训练|变式题|拓展提升|课后练习|基础过关|强化训练|专题训练|同步练习)')
NUM=re.compile(r'\n\s*(\d{1,2})\s*[\.、]\s*(解|已知|如图|计算|设|证明|化简|题|根据|求|列式)')
rows=con.execute("SELECT id,resource_id,seq,analysis,stem,answer FROM questions WHERE pickable=1").fetchall()
A=[]; B=[]
for r in rows:
    an=nz(r["analysis"])
    if len(an)<50: continue
    pos=0
    hits=[m.start() for m in GRP.finditer(an)]
    # 题组标题须出现在解析后 40%（尾部吞题）
    if hits and max(hits)>len(an)*0.4:
        A.append((r["id"],r["resource_id"],len(an),max(hits),nz(r["stem"])[:30].replace("\n"," ")))
        continue
    tail=an[-160:]
    nums=NUM.findall(tail)
    if len(nums)>=2:
        B.append((r["id"],r["resource_id"],len(an),len(nums),nz(r["stem"])[:30].replace("\n"," ")))
print("A 题组标题尾部:",len(A)," B 尾部连续小题号:",len(B))
print("\n-- A 样例 --")
for x in A[:15]: print("  #%d rid=%s 长=%d pos=%d %s"%x)
print("\n-- B 样例 --")
for x in B[:15]: print("  #%d rid=%s 长=%d 号=%d %s"%x)
random.seed(7)
print("\n-- A 随机抽样 12 --")
for x in random.sample(A,min(12,len(A))):
    r=con.execute("SELECT analysis FROM questions WHERE id=?",(x[0],)).fetchone()
    print("  #%d 尾:%s"%(x[0],nz(r["analysis"])[-110:].replace("\n"," ")))
con.close()
