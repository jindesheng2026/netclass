# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, json, struct
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
rows=[]
with open(r'E:\jin\netclass\scratch\D26\D26R_回源分层.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): rows.append(r)
ids=[int(r['qid']) for r in rows]
ph='%s'%','.join('?'*len(ids))
# 护栏
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
EX={1203066,1202862,1048129,143400,807060}
print('护栏命中 golden=%d answers=%d manual=%d'%(len(g),len(an),len(mb)))

IMG_RE=re=__import__('re').compile(r'【IMG:([^】]+)】')
def png_size(b):
    if b[:8]==b'\x89PNG\r\n\x1a\n':
        w,h=struct.unpack('>II',b[16:24]); return w,h
    return None
def jpg_size(b):
    i=2
    while i<len(b):
        if b[i]!=0xFF: i+=1; continue
        m=b[i+1]
        if m in (0xC0,0xC1,0xC2,0xC3):
            h,w=struct.unpack('>HH',b[i+5:i+9]); return w,h
        if m in (0xD8,0xD9) or 0xD0<=m<=0xD7: i+=2; continue
        ln=struct.unpack('>H',b[i+2:i+4])[0]; i+=2+ln
    return None

out=[]
for r in rows:
    qid=int(r['qid']); rid=int(r['rid']); cat=r['cat']
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q:
        out.append((qid,rid,cat,'MISSING','','','','')); continue
    imgs=q['images'] or '[]'
    try: ilist=json.loads(imgs)
    except: ilist=IMG_RE.findall(imgs) if isinstance(imgs,str) else []
    stem_imgs=IMG_RE.findall(q['stem'] or '')
    ans=q['answer'] or ''
    ans_img=bool(IMG_RE.search(ans))
    ha=q['has_answer']
    md=os.path.join(config.MEDIA_DIR,str(rid))
    detail=[]
    for fn in ilist:
        p=os.path.join(md,fn) if not os.path.isabs(str(fn)) else str(fn)
        if not os.path.exists(p):
            detail.append(fn+':NA'); continue
        sz=os.path.getsize(p)
        ext=os.path.splitext(fn)[1].lower()
        dim=''
        if ext in ('.wmf','.emf'): dim='VEC'
        else:
            b=open(p,'rb').read()
            d=png_size(b) or jpg_size(b)
            dim='%dx%d'%(d[0],d[1]) if d else '?'
        detail.append('%s[%s,%dB]'%(fn,dim,sz))
    out.append((qid,rid,cat,'ha=%d'%ha,'ansimg=%d'%ans_img,'opt_n=%s'%q['opts_bad'],'pick=%s'%q['pickable'],'; '.join(detail)[:160]))

# 分档汇总
from collections import Counter
cc=Counter(o[2] for o in out)
print('分档',dict(cc))
ok=[o for o in out if o[2]=='OK_IMG']
print('\n== OK_IMG 34 实况 ==')
for o in ok: print(o[0],o[3],o[4],o[5],o[6],'|',o[7])
db.close()
