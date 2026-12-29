# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT f.qid,f.detail,q.resource_id,q.stem,q.images,q.options,q.qtype
 FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid
 WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
IMG=re.compile(r'【IMG:([^】]+)】')
stat=collections.Counter()
samples={}
for r in rows:
    kind="plus" if r["detail"].startswith("banner_plus") else "only"
    imgs=IMG.findall(r["stem"] or "")
    try: il=json.loads(r["images"] or "[]")
    except: il=[]
    disk=[]
    for fn in imgs:
        disk.append(os.path.isfile(os.path.join(MED,str(r["resource_id"]),fn)))
    has_disk=any(disk) if imgs else None
    key=(kind, "stemIMG" if imgs else "noIMG", "diskY" if has_disk else ("diskN" if imgs else "-"))
    stat[key]+=1
    samples.setdefault(key,[]).append((r["qid"],r["resource_id"],(r["stem"] or "")[:34].replace("\n"," ")))
for k,c in stat.most_common():
    print(k,c)
    for s in samples[k][:4]: print("    #%d rid=%s %s"%s)
con.close()
