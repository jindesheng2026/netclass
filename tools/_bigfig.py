import sqlite3,re,os
from PIL import Image
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
I=re.compile(r'【IMG:([^】]+)】')
rows=c.execute("select id,resource_id,stem,analysis from questions where pickable=1").fetchall()
hit=set(); n=0
for qid,rid,s,an in rows:
    if '如图' in (s or ''): continue
    for fn in I.findall(s or '')+I.findall(an or ''):
        p=os.path.join(r"E:\jin\netclass\data\media",str(rid),fn)
        if not os.path.exists(p): continue
        try:
            im=Image.open(p); w,h=im.width,im.height
        except Exception: continue
        if w>=700 and h>=700 and 0.35<=h/float(w)<=3.0:
            hit.add(qid); n+=1
print("命中题(近似):",len(hit),"图引用",n)
