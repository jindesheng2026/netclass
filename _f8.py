import sys, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db
rows=db.qall("select id,resource_id,stem from questions where pickable=1 and stem like '%【FIG:%' limit 200")
FIG=re.compile(r"【FIG:([^】]+)】")
stat={"exists":0,"miss":0,"noext":0}
ex=[]
for r in rows:
    for f in FIG.findall(r["stem"] or ""):
        p=os.path.join(r"E:\jin\netclass\data\media",str(r["resource_id"]),os.path.basename(f))
        if os.path.exists(p): stat["exists"]+=1
        else:
            stat["miss"]+=1
            if len(ex)<5: ex.append((r["id"],r["resource_id"],f))
print(len(rows),"条抽样",stat)
for e in ex: print("  缺:",e)
