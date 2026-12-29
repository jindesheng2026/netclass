# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, struct, hashlib
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
IMG_RE=__import__('re').compile(r'【IMG:([^】]+)】')
def dims(p):
    ext=os.path.splitext(p)[1].lower()
    if ext in ('.wmf','.emf'): return None,'VEC'
    b=open(p,'rb').read()
    if b[:8]==b'\x89PNG\r\n\x1a\n':
        w,h=struct.unpack('>II',b[16:24]); return (w,h),'png'
    i=2
    while i<len(b):
        if b[i]!=0xFF: i+=1; continue
        m=b[i+1]
        if m in (0xC0,0xC1,0xC2,0xC3):
            h,w=struct.unpack('>HH',b[i+5:i+9]); return (w,h),'jpg'
        if m in (0xD8,0xD9) or 0xD0<=m<=0xD7: i+=2; continue
        ln=struct.unpack('>H',b[i+2:i+4])[0]; i+=2+ln
    return None,'?'
# 占位指纹（全桶跨rid>=3）
rows=[]
with open(r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(r)
md5rids={}
for r in rows:
    q=db.execute("SELECT images,resource_id FROM questions WHERE id=?",(int(r['qid']),)).fetchone()
    if not q: continue
    try: il=json.loads(q['images'] or '[]')
    except: il=[]
    for fn in il:
        p=os.path.join(config.MEDIA_DIR,str(q['resource_id']),fn)
        if os.path.exists(p): md5rids.setdefault(hashlib.md5(open(p,'rb').read()).hexdigest()[:10],set()).add(q['resource_id'])
PLACEH=set(h for h,s in md5rids.items() if len(s)>=3)

for qid in [1616971,1616994,2102960,2104083,2121281]:
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*90); print(f'#{qid} rid={q["resource_id"]} qt={q["qtype"]}')
    for field,label in [('stem','题干'),('options','选项'),('analysis','解析')]:
        txt=q[field] or ''
        refs=IMG_RE.findall(txt)
        print(f' {label} IMG引用{len(refs)}: {refs}')
    try: il=json.loads(q['images'] or '[]')
    except: il=[]
    md=os.path.join(config.MEDIA_DIR,str(q['resource_id']))
    for fn in il:
        p=os.path.join(md,fn)
        if not os.path.exists(p): print('  ',fn,'NA'); continue
        d,ext=dims(p); h=hashlib.md5(open(p,'rb').read()).hexdigest()[:10]
        tag='占位' if h in PLACEH else ('碎' if d and min(d)<=8 else '真图')
        print('  ',fn,d,ext,os.path.getsize(p),'B',tag)
db.close()
