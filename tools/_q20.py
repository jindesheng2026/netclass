import sqlite3,re,json,os
from PIL import Image
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]*)】'); HINT=re.compile(r'如图|图中|图所示|图示')
rows=c.execute("select id,resource_id,seq,stem,options from questions where pickable=1 and qtype in ('choice','multi') and options like '%【IMG:%' and stem not like '%【IMG:%'").fetchall()
A=[]
for r in rows:
    try: opts=json.loads(r['options'] or '[]')
    except: continue
    wi=[i for i,o in enumerate(opts) if IMG.search(o or '')]
    if len(wi)!=1: continue
    if not HINT.search(r['stem'] or ''): continue
    fn=IMG.search(opts[wi[0]]).group(1)
    p=os.path.join(r"E:\jin\netclass\data\media",str(r['resource_id']),fn)
    w=h=0; sz=0
    try:
        if os.path.exists(p):
            im=Image.open(p); w,h=im.width,im.height; sz=os.path.getsize(p)
    except Exception: pass
    A.append((r,wi[0],fn,w,h,sz))
print("题干无图标记、图只在选项里: %d 题 / %d 卷"%(len(A),len(set(x[0]['resource_id'] for x in A))))
big=[x for x in A if x[4]>=700]
print("图高>=700: %d 题 / %d 卷"%(len(big),len(set(x[0]['resource_id'] for x in big))))
for r,i,fn,w,h,sz in big[:10]:
    print("  #%d 卷%d 第%d项 %s %dx%d %dKB"%(r['id'],r['resource_id'],i+1,fn,w,h,sz//1024))
