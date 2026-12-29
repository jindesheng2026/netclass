import sqlite3,os,json
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
base=r"E:\jin\netclass\data\media"
cache={}
def fs(rid,fn):
    k=(rid,fn)
    if k in cache: return cache[k]
    p=os.path.join(base,str(rid),fn); v=os.path.getsize(p) if os.path.exists(p) else -1
    cache[k]=v; return v
rows=c.execute("select id,resource_id,images,has_answer,length(stem) L from questions where pickable=1 and images is not null and images!='[]' and has_answer=1 and length(stem)<400").fetchall()
cnt=0; subj={}
for r in rows:
    try: ims=json.loads(r['images'])
    except: continue
    if ims and max(fs(r['resource_id'],f) for f in ims)>120000: cnt+=1
print("整页图题中 has_answer=1:", cnt)
print("池内:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("可出卷:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
