# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct, hashlib, json, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
def dim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',0,0)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',0,0)
    return ('?',0,0)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
# 按 rid 聚合源卷 md5 集合
src_md5={}
rids=set(r[1] for r in rows)
for rid in rids:
    rp=db.execute("SELECT path,ext FROM resources WHERE id=?",(rid,)).fetchone()
    p,ext=rp
    s={}
    if ext=='.docx':
        try:
            z=zipfile.ZipFile(p)
            for n in z.namelist():
                if n.startswith('word/media/') and not n.endswith('/'):
                    b=z.read(n); s[hashlib.md5(b).hexdigest()]=len(b)
        except Exception: pass
    src_md5[rid]=s
hit=miss=missdoc=0; miss_list=[]
for q,rid,imgs,p,ext in rows:
    if ext=='.doc': missdoc+=1; continue
    s=src_md5[rid]
    if not s: missdoc+=1; continue
    for f in json.loads(imgs):
        fp=os.path.join(MED,str(rid),f)
        if not os.path.exists(fp): continue
        b=open(fp,'rb').read(); d=dim(b)
        if d[0]=='png' and (d[1]<=8 or d[2]<=8):
            if hashlib.md5(b).hexdigest() in s: hit+=1
            else:
                miss+=1; miss_list.append((q,rid,f,d[1:],len(b)))
print("碎图 md5 命中源卷",hit,"未命中",miss,"doc/不可达",missdoc)
for x in miss_list[:30]: print(" MISS",x)
db.close()
