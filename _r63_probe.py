# -*- coding: utf-8 -*-
import os, time, sqlite3, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
import config
t=time.time()
md=config.MEDIA_DIR
dirs=[d for d in os.listdir(md) if os.path.isdir(os.path.join(md,d))]
print("卷目录数:",len(dirs),"%.1fs"%(time.time()-t))
tot=0; ext={}
for d in dirs:
    p=os.path.join(md,d)
    try:
        for e in os.scandir(p):
            tot+=1
            ex=os.path.splitext(e.name)[1].lower()
            ext[ex]=ext.get(ex,0)+1
    except Exception: pass
print("总文件:",tot,"%.1fs"%(time.time()-t))
print("扩展名:",dict(sorted(ext.items(),key=lambda x:-x[1])[:12]))
# 引用图数
c=sqlite3.connect(r"data\app.db",timeout=900)
import app
ref=0; refset=set()
for (images,) in c.execute("SELECT images FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]'"):
    try:
        import json
        for f in json.loads(images): refset.add(f)
    except Exception: pass
print("库内引用图文件名(去重):",len(refset),"%.1fs"%(time.time()-t))
c.close()
