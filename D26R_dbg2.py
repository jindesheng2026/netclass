# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, collections, struct, hashlib, zipfile
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
print("ext",collections.Counter(r[3] for r in rows))
extimg=collections.Counter()
for q,rid,imgs,ext in rows[:20]:
    for f in json.loads(imgs):
        e=f.lower().rsplit('.',1)[-1]; extimg[e]+=1
print("库内图扩展名(前20题)",extimg)
# rid16271 详情
r=db.execute("SELECT resource_id,images,ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.id=1059519").fetchone()
print("1059519 rid",r[0],"ext",r[2],"imgs",r[1])
for f in json.loads(r[1]):
    fp=os.path.join(MED,str(r[0]),f); b=open(fp,'rb').read()
    print("  ",f,len(b),b[:8].hex())
db.close()
