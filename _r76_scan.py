# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
MEDIA=r"data\media"
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=[]; n=0; miss=0
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.images,q.pickable,q.is_final,
  q.opts_bad,q.has_answer,r.subject,r.name FROM questions q
  LEFT JOIN resources r ON r.id=q.resource_id
  WHERE q.images IS NOT NULL AND q.images NOT IN ('[]','')"""):
    n+=1
    try: imgs=json.loads(r['images'] or '[]')
    except: continue
    if not imgs: continue
    big=[]
    for fn in imgs:
        fp=os.path.join(MEDIA,str(r['rid']),fn)
        if os.path.exists(fp):
            sz=os.path.getsize(fp)
            if sz>=150_000: big.append((fn,sz))
        else: miss+=1
    if big:
        inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
        rows.append({"题id":r['id'],"卷id":r['rid'],"题号":r['seq'],"题型":r['qtype'],
          "学科":(r['subject'] or "").strip(),"在池":int(inpool),
          "大图":",".join(f"{f}({s//1024}KB)" for f,s in big),"图数":len(imgs),
          "卷名":(r['name'] or "")[:34]})
print("带图题",n,"缺文件",miss,"大文件候选",len(rows),"在池",sum(x['在池'] for x in rows))
with open(r"data\export\题干挂整页跨题大图候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c.close()
