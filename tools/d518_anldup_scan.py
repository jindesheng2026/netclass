# -*- coding: utf-8 -*-
# D518 解析双段叠加扫描 dry：同一小问解答在概述段与展开段各出现一次
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
NUM=re.compile(r'[（(]\s*[1-9]\s*[)）]')
rows=con.execute("SELECT id,resource_id,analysis,stem FROM questions WHERE pickable=1").fetchall()
hit=[]; two_seq=[]
for r in rows:
    an=nz(r["analysis"])
    if len(an)<40: continue
    nums=NUM.findall(an)
    n1=an.count("（1）")+an.count("(1)")
    jie=an.count("解：")+an.count("解:")
    # 双段：小问1出现≥2 且 出现“解：”展开段
    if n1>=2 and jie>=1:
        hit.append((r["id"],r["resource_id"],len(an),n1,jie,nz(r["stem"])[:40].replace("\n"," ")))
print("解析双段叠加候选:",len(hit))
print("按解析长度分布:", collections.Counter("<%d"%(len//100*100) for _,_,len,_,_,_ in hit).most_common())
for x in hit[:25]:
    print("  #%d rid=%s 长=%d (1)=%d 解=%d 干:%s"%x)
con.close()
