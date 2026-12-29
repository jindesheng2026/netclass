# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
REF=re.compile(r'如图|下图|上图|右图|左图|图中|见图|图所示|图\d|坐标系如图|示意图|如图所示|图①|图②|图1|图2')
SELF=re.compile(r'画出|作图|作示意图|作出|补全|补画|连线|连接下列|设计|请画')
hit=[]
for r in rows:
    s=r["stem"] or ""; o=r["options"] or ""; an=r["analysis"] or ""
    if not REF.search(s) or SELF.search(s): continue
    if IMG.search(s) or IMG.search(o) or IMG.search(an): continue
    hit.append(r)
def rid_imgs(rid):
    d=os.path.join(MED,str(rid))
    if not os.path.isdir(d): return []
    out=[]
    for fn in os.listdir(d):
        if fn.lower().endswith((".png",".jpg",".jpeg",".gif",".webp")):
            out.append(fn)
    return out
random.seed(41)
sample=random.sample(hit,min(30,len(hit)))
disk_has=0; disk_no=0
for r in sample:
    im=rid_imgs(r["resource_id"])
    mark="有图" if im else "无图"
    if im: disk_has+=1
    else: disk_no+=1
    print("#%d rid=%s [%s] 磁盘图:%s | %s"%(r["id"],r["resource_id"],r["qtype"],mark,(r["stem"] or "").replace("\n"," ")[:34]))
print("\n抽样 磁盘有图:",disk_has," 无图:",disk_no)
con.close()
