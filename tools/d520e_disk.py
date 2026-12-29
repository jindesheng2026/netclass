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
    return [fn for fn in os.listdir(d) if fn.lower().endswith((".png",".jpg",".jpeg",".gif",".webp"))]
disk_has=0; disk_no=0; no_dir=0
rid_map=collections.defaultdict(list)
for r in hit:
    im=rid_imgs(r["resource_id"])
    rid_map[r["resource_id"]].append((r["id"],len(im)))
    if not os.path.isdir(os.path.join(MED,str(r["resource_id"]))): no_dir+=1
    elif im: disk_has+=1
    else: disk_no+=1
print("称图无标记收紧:",len(hit)," 磁盘有图:",disk_has," 磁盘空目录:",disk_no," 无目录:",no_dir)
# 游离图：rid 目录图数 > 该 rid 已挂标记图数
lib={}
for r in rows:
    lib.setdefault(r["resource_id"],[]).append(r)
loose=0
for rid,q in rid_map.items():
    rs=lib.get(rid,[])
    tagged=0
    for rr in rs:
        tagged+=len(IMG.findall(rr["stem"] or ""))+len(IMG.findall(rr["options"] or ""))+len(IMG.findall(rr["analysis"] or ""))
    ndisk=len(rid_imgs(rid))
    if ndisk>tagged: loose+=1
print("rid 目录图多于已挂标记数(存在游离图)的 rid 数:",loose)
con.close()
