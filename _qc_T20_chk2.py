import sys, os, re; sys.path.insert(0,r"E:\jin\netclass")
import db
IMG=re.compile(r"【IMG:([^】]+)】")
rows=db.qall("select id,resource_id,stem,options,answer,analysis from questions where id in (select id from _qc_T20_bak)")
ok=miss=0; mlist=[]
for r in rows:
    for c in ("stem","options","answer","analysis"):
        for f in IMG.findall(r[c] or ""):
            p=os.path.join(r"E:\jin\netclass\data\media",str(r["resource_id"]),os.path.basename(f))
            if os.path.exists(p): ok+=1
            else:
                miss+=1
                if len(mlist)<5: mlist.append((r["id"],r["resource_id"],c,os.path.basename(f)))
print("总图", ok+miss, "在盘", ok, "缺", miss)
for m in mlist: print("  缺:",m)
