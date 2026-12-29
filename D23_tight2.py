# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D23\D23_分层.csv',encoding='utf-8-sig')))
clean=[r['qid'] for r in rows if r['cat']=='CLEAN_花括号待核']
KEEP=[]; hold=collections.Counter()
for q in clean:
    q=int(q); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0] or '',d[1] or '',d[2] or ''
    blob=stem+'\n'+ans
    rsn=[]
    if re.search(r'\d\s*/\s*\d|\d\s+\d\s*\n|⁄',blob): rsn.append('FRAC')
    if re.search(r'[³£²⁰ð]',ans): rsn.append('ENDCODE')
    if re.search(r'[<≤≥>]\s*$|=\s*[．。]?\s*$|\(\d+\)\s*[．。]?\s*$|=\s*$',ans.strip()): rsn.append('HALF')
    if re.search(r'页\s*共|第\s*\d+\s*页|微信|93943383|【知识点】|【考点】|专题\s*\d|菁优|学而思',stem+ana): rsn.append('WATER')
    # 题干方程行数：含 = 或 <> 的行
    eqlines=[l for l in stem.split('\n') if re.search(r'[=<>≤≥]',l)]
    if len(eqlines)<2: rsn.append('EQ_MISS')
    if rsn:
        for x in rsn: hold[x]+=1
    else: KEEP.append(q)
print("HOLD",dict(hold)," KEEP",len(KEEP))
print(KEEP)
db.close()
