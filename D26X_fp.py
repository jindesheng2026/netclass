# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, struct
from collections import Counter
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
rows=[]
with open(r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(r)

IMG_RE=__import__('re').compile(r'【IMG:([^】]+)】')
def dims(p):
    ext=os.path.splitext(p)[1].lower()
    if ext in ('.wmf','.emf'): return 'VEC',os.path.getsize(p)
    b=open(p,'rb').read()
    if b[:8]==b'\x89PNG\r\n\x1a\n':
        w,h=struct.unpack('>II',b[16:24]); return '%dx%d'%(w,h),os.path.getsize(p)
    i=2
    while i<len(b):
        if b[i]!=0xFF: i+=1; continue
        m=b[i+1]
        if m in (0xC0,0xC1,0xC2,0xC3):
            h,w=struct.unpack('>HH',b[i+5:i+9]); return '%dx%d'%(w,h),os.path.getsize(p)
        if m in (0xD8,0xD9) or 0xD0<=m<=0xD7: i+=2; continue
        ln=struct.unpack('>H',b[i+2:i+4])[0]; i+=2+ln
    return '?',os.path.getsize(p)

fp=Counter(); qimg={}
for r in rows:
    qid=int(r['qid']); rid=int(r['rid']); cat=r['cat']
    q=db.execute("SELECT images FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: continue
    try: ilist=json.loads(q['images'] or '[]')
    except: ilist=IMG_RE.findall(q['images'] or '')
    md=os.path.join(config.MEDIA_DIR,str(rid))
    entries=[]
    for fn in ilist:
        p=os.path.join(md,fn)
        if not os.path.exists(p): entries.append((fn,'NA',-1)); continue
        d,s=dims(p); fp[(d,s)]+=1; entries.append((fn,d,s))
    qimg[qid]=(rid,cat,entries)

print('== 图指纹频次 top40 ==')
for (d,s),n in fp.most_common(40):
    print(f'{n:3d}  {d:12s} {s}B')
db.close()
