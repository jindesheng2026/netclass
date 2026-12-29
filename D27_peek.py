# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, struct, hashlib
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
IDS=[1729264,2181974]
# 护栏
ph='%s'%','.join('?'*len(IDS))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",IDS))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",IDS))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",IDS))
print('护栏 golden',g,'answers',an,'manual',mb)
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
for qid in IDS:
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*100)
    if not q: print(qid,'MISSING'); continue
    print(f'#{qid} rid={q["resource_id"]} qt={q["qtype"]} ha={q["has_answer"]} pick={q["pickable"]} txt_bad={q["txt_bad"]} reason={q["txt_reason"]}')
    print('STEM:',(q['stem'] or ''))
    print('OPTIONS:',(q['options'] or ''))
    print('ANSWER:',(q['answer'] or ''))
    print('ANALYSIS:',(q['analysis'] or ''))
    print('KP:',q['kp'],' opts_bad=',q['opts_bad'],' cond_bad=',q['cond_bad'])
    try: il=json.loads(q['images'] or '[]')
    except: il=IMG_RE.findall(q['images'] or '')
    md=os.path.join(config.MEDIA_DIR,str(q['resource_id']))
    for fn in il:
        p=os.path.join(md,fn)
        if not os.path.exists(p): print('  IMG',fn,'NA'); continue
        d,ext=dims(p); print('  IMG',fn,d,ext,os.path.getsize(p),'B')
db.close()
