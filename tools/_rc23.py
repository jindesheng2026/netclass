import sqlite3,os,json
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
print("#1295954 pickable=",c.execute("select pickable from questions where id=1295954").fetchone()[0])
print("池内:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("可出卷:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
# 整页贴图统计
base=r"E:\jin\netclass\data\media"
size_cache={}
def fsize(rid,fn):
    k=(rid,fn)
    if k in size_cache: return size_cache[k]
    p=os.path.join(base,str(rid),fn); v=os.path.getsize(p) if os.path.exists(p) else -1
    size_cache[k]=v; return v
rows=c.execute("select id,resource_id,images,length(stem) L from questions where pickable=1 and images is not null and images!='[]'").fetchall()
big=[]; n=0
for r in rows:
    try: ims=json.loads(r['images'])
    except: continue
    if not ims: continue
    n+=1
    m=max(fsize(r['resource_id'],f) for f in ims)
    if m>120000 and r['L']<400:
        big.append((r,m))
print("有图题 %d，整页大图(>120KB)+题干<400字 %d 题 / %d 卷"%(n,len(big),len(set(x[0]['resource_id'] for x in big))))
