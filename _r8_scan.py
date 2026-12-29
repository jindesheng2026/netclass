import sys, re, os; sys.path.insert(0,r"E:\jin\netclass")
import db
n=db.q1("select count(*) c from questions where pickable=1 and stem like '%%.wmf】%%'")[0] if False else db.q1("select count(*) as c from questions where pickable=1 and stem like ?",("%.wmf】%",))
print("stem 含 wmf 的题:",n["c"])
rows=db.qall("select id,resource_id,stem,analysis from questions where pickable=1 and stem like ? limit 6000",("%.wmf】%",))
tiny=0; tot=0; qhit=set(); samp=[]
for r in rows:
    txt=(r["stem"] or "")+(r["analysis"] or "")
    for m in re.finditer(r"【IMG:([^】]+\.wmf)】",txt):
        tot+=1
        fp=os.path.join(r"E:\jin\netclass\data\media",str(r["resource_id"]),m.group(1))
        if not os.path.exists(fp): continue
        try:
            from PIL import Image
            im=Image.open(fp)
            if im.width<=20 and im.height<=20:
                tiny+=1; qhit.add(r["id"])
                if len(samp)<4: samp.append((r["id"],m.group(1),im.size))
        except Exception: pass
print("抽样题数 %d / wmf 引用 %d / ≤20×20 的 %d / 命中题 %d"%(len(rows),tot,tiny,len(qhit)))
for s in samp: print("  ",s)
