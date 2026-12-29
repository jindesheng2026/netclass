# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, zipfile, hashlib, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rp=db.execute("SELECT path FROM resources WHERE id=16271").fetchone()
z=zipfile.ZipFile(rp[0])
src={}
for n in z.namelist():
    if n.startswith('word/media/') and not n.endswith('/'):
        b=z.read(n); src[hashlib.md5(b).hexdigest()]=(os.path.basename(n),len(b))
print("源图数",len(src))
r=db.execute("SELECT images FROM questions WHERE id=1059519").fetchone()
for f in json.loads(r[0]):
    fp=os.path.join(MED,'16271',f); b=open(fp,'rb').read()
    m=hashlib.md5(b).hexdigest()
    print(f,len(b),"命中" if m in src else "未命中",src.get(m))
db.close()
