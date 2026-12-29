# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=list(csv.DictReader(open(r'E:\jin\netclass\scratch\D23\D23_分层.csv',encoding='utf-8-sig')))
clean=[r['qid'] for r in rows if r['cat']=='CLEAN_花括号待核']
# 复算 KEEP
KEEP=[]
for q in clean:
    q=int(q); d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    stem,ans,ana=d[0] or '',d[1] or '',d[2] or ''
    if re.search(r'[<≤≥>]\s*$|=\s*[．。]?\s*$|\(\d+\)\s*[．。]?\s*$|³\s*$|£\s*$|=\s*$',ans.strip()): continue
    if re.search(r'\d\s*/\s*\d',stem+ans): continue
    if re.search(r'页\s*共|第\s*\d+\s*页|微信|93943383|【知识点】|【考点】|专题\s*\d|菁优|学而思',stem+ana): continue
    KEEP.append(q)
for q in KEEP[:24]:
    d=db.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    print("="*70)
    print(f"#{q} ANS:",d[1])
    print(" STEM:",(d[0] or '')[:130].replace('\n','|'))
db.close()
