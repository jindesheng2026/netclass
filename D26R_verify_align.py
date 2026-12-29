# -*- coding: utf-8 -*-
import sqlite3, os, sys, zipfile, re, struct, hashlib, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
MED=config.MEDIA_DIR
def dim(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
    if b[:3]==b'\xff\xd8\xff': return ('jpg',)
    if b[:4]==b'\xd7\xcd\xc6\x9a': return ('wmf',)
    return ('?',)
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for q in (1616994,1616971,1281614):
    r=db.execute("SELECT resource_id,images,stem FROM questions WHERE id=?",(q,)).fetchone()
    rid=r[0]; imgs=json.loads(r[1])
    rp=db.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    z=zipfile.ZipFile(rp[0])
    rels=z.read('word/_rels/document.xml.rels').decode('utf-8','ignore')
    relmap=dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"',rels))
    doc=z.read('word/document.xml').decode('utf-8','ignore')
    order=[relmap[e] for e in re.findall(r'r:embed="(rId\d+)"',doc) if relmap.get(e)]
    print("="*70,f"#{q} rid={rid} 源order={len(order)}")
    print(" 库images:",imgs)
    for f in imgs:
        i=int(re.match(r'p\d+_(\d+)\.',f).group(1))
        libp=os.path.join(MED,str(rid),f)
        lb=open(libp,'rb').read()
        s=order[i-1] if i-1<len(order) else 'NA'
        sb=z.read('word/media/'+s) if s!='NA' else b''
        print(f"  LIB idx{i} {f} {dim(lb)} {len(lb)} md5={hashlib.md5(lb).hexdigest()[:8]} | SRC {s} {dim(sb)} {len(sb)} md5={hashlib.md5(sb).hexdigest()[:8]} same={lb==sb}")
db.close()
