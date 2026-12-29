import sys, os, re, collections; sys.path.insert(0,r"E:\jin\netclass")
import db
IMG=re.compile(r"【IMG:([^】]+)】"); PN=re.compile(r"^p(\d+)_")
BASE=r"E:\jin\netclass\data\media"
COND="options like '%【IMG:%' or answer like '%【IMG:%' or analysis like '%【IMG:%'"
st=collections.Counter(); ex=[]
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    rows=conn.execute("select id,resource_id,options,answer,analysis from questions where "+COND+" limit 3000").fetchall()
for r in rows:
    for i,c in enumerate(("options","answer","analysis")):
        for f in IMG.findall(r[i+2] or ""):
            fn=os.path.basename(f)
            if os.path.exists(os.path.join(BASE,str(r[1]),fn)): continue
            m=PN.match(fn)
            if not m: st["无编号"]+=1; continue
            n=int(m.group(1))
            key="p=rid+1" if n==r[1]+1 else ("p=rid" if n==r[1] else "p其他(%+d)"%(n-r[1]))
            st["p=rid+1" if n==r[1]+1 else st_key if False else ("p=rid" if n==r[1] else "其他")]+=1
            if n!=r[1]+1 and len(ex)<5: ex.append((r[1],fn,n-r[1]))
print(st, "样本", len(rows))
for e in ex: print("  ",e)
