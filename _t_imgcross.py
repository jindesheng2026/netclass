import sqlite3, json, re, collections
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
REF=re.compile(r"【IMG:(p\d+_x[0-9²³]+_[0-9]+_[0-9]+\.png)】")
rows=c.execute("select id,resource_id,seq,stem,images from questions order by resource_id,seq").fetchall()
cur=None; prev_imgs=set(); hits=[]
vols=set(); qids=[]
for qid,rid,seq,stem,imgs in rows:
    if rid!=cur: cur=rid; prev_imgs=set()
    try: lst=json.loads(imgs) if imgs else []
    except Exception: lst=[]
    lst=[x for x in lst if isinstance(x,str)]
    refs=REF.findall(stem or "")
    for g in refs:
        g2=g.replace("x²_","x2_").replace("x³_","x3_")
        if g2 in prev_imgs and g2 not in lst:
            hits.append((rid,qid,seq,g)); vols.add(rid); qids.append(qid)
    prev_imgs=set(lst)
print(f"stem 引用「上一题的图」且本题 images 不含它: {len(hits)} 处, {len(qids)} 题, {len(vols)} 卷")
for h in hits[:12]: print(" ",h)
