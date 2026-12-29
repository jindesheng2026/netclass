import sqlite3, json, re, collections
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
REF=re.compile(r"【IMG:(p\d+_x[0-9²³]+_[0-9]+_[0-9]+\.png)】")
PG=re.compile(r"p\d+_x([0-9²³]+)_")
def pg(nm):
    m=PG.search(nm); 
    if not m: return None
    s=m.group(1).replace("²","2").replace("³","3")
    return int(s) if s.isdigit() else None
rows=c.execute("select id,resource_id,seq,stem,images from questions order by resource_id,seq").fetchall()
cur=None; prev=set(); prevq=None
susp=[]; vols=set()
for qid,rid,seq,stem,imgs in rows:
    if rid!=cur: cur=rid; prev=set(); prevq=None
    try: lst=json.loads(imgs) if imgs else []
    except Exception: lst=[]
    lst=[x for x in lst if isinstance(x,str)]
    pgs=[pg(x) for x in lst]; pgs=[p for p in pgs if p]
    P=max(pgs) if pgs else None
    refs=[g.replace("x²_","x2_").replace("x³_","x3_") for g in REF.findall(stem or "")]
    if P is not None and prevq is not None:
        for g in refs:
            gg=pg(g)
            if gg is not None and gg<P and g in prev:
                susp.append((rid,qid,seq,g,"本题页%d"%P,"上题q%d"%prevq)); vols.add(rid)
    prev=set(lst); prevq=qid
print(f"页码判据 suspects: {len(susp)} 题 / {len(vols)} 卷")
for s in susp[:15]: print(" ",s)
