# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, zipfile, hashlib, struct, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
def dim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return ('png',)+struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',0,0)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',0,0)
    return ('?',0,0)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT q.id,q.resource_id,q.images,r.path,r.ext FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.txt_reason LIKE '%破图%' ORDER BY q.id""").fetchall()
cache={}
def src_md5(rid,p,ext):
    if rid in cache: return cache[rid]
    s={}
    if ext=='.docx':
        try:
            z=zipfile.ZipFile(p)
            for n in z.namelist():
                if n.startswith('word/media/') and not n.endswith('/'):
                    b=z.read(n); s[hashlib.md5(b).hexdigest()]=len(b)
        except Exception as e:
            s={'__err__':str(e)[:30]}
    cache[rid]=s; return s
stat=collections.Counter(); miss=[]; doc=[]
for q,rid,imgs,p,ext in rows:
    if ext=='.doc':
        doc.append(q); continue
    s=src_md5(rid,p,ext)
    if '__err__' in s: stat['ZIP_ERR']+=1; continue
    for f in json.loads(imgs):
        fp=os.path.join(MED,str(rid),f)
        if not os.path.exists(fp): stat['LIB_MISS']+=1; continue
        b=open(fp,'rb').read(); d=dim(b); m=hashlib.md5(b).hexdigest()
        tiny = d[0]=='png' and (d[1]<=8 or d[2]<=8)
        if m in s:
            stat['TINY_SRC' if tiny else 'OK_SRC']+=1
        else:
            stat['TINY_NOSRC' if tiny else 'OK_NOSRC']+=1
            if tiny: miss.append((q,rid,f,d[1:],len(b)))
print(stat)
print("doc卷题",len(doc),doc)
print("未命中碎图",len(miss))
for x in miss[:30]: print(" ",x)
db.close()
