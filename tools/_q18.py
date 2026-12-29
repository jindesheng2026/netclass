import sqlite3,re,json,os
from PIL import Image
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]*)】'); HINT=re.compile(r'如图|图中|图所示|图示')
rows=c.execute("select id,resource_id,seq,stem,options,images from questions where pickable=1 and qtype in ('choice','multi') and options like '%【IMG:%'").fetchall()
A=[]
for r in rows:
    try: opts=json.loads(r['options'] or '[]')
    except: continue
    wi=[i for i,o in enumerate(opts) if IMG.search(o or '')]
    if len(wi)!=1: continue
    if not HINT.search(r['stem'] or ''): continue
    if (r['images'] or '[]') not in ('[]',''): continue   # 题干已有图，不算
    A.append((r,wi[0],IMG.search(opts[wi[0]]).group(1)))
print("A' 题干有'如图'但无图、图在选项里: %d 题 / %d 卷"%(len(A),len(set(x[0]['resource_id'] for x in A))))
big=0
for r,i,fn in A[:12]:
    p=os.path.join(r"E:\jin\netclass\data\media",str(r['resource_id']),fn)
    s=''; 
    if os.path.exists(p):
        im=Image.open(p); s="%dx%d %dKB"%(im.width,im.height,os.path.getsize(p)//1024)
        if im.height>=700: big+=1
    print("  #%d 卷%d 第%d项 %s %s"%(r['id'],r['resource_id'],i+1,fn,s))
    print("     ",(r['stem'] or '')[:70].replace(chr(10),' '))
