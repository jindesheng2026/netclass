# -*- coding: utf-8 -*-
import csv, os, sqlite3
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
b06=list(csv.DictReader(open(os.path.join(EXP,'_r105_B06全库分级_20261216.csv'),encoding='utf-8-sig')))
arith={r['题目id'] for r in b06 if r['分级']=='B符号待辨' and r['在池']=='是'}
d486=list(csv.DictReader(open(os.path.join(EXP,'_r96_Ä符号处置台账_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(ROOT+r'\data\app.db'); con.row_factory=sqlite3.Row
pool=[]
for r in d486:
    q=con.execute("SELECT id,has_answer,pickable,is_final FROM questions WHERE id=?",(r['id'],)).fetchone()
    if q and q['pickable']==1 and q['is_final']==1: pool.append(r['id'])
con.close()
print('D486 在池',len(pool))
print('在池但未进符号待辨:',[x for x in pool if x not in arith])
print('符号待辨在池',len(arith))
for r in b06:
    if r['分级']=='B符号待辨' and r['在池']=='是':
        print(' ',r['题目id'],r['年级'],r['学科'],r['题干摘要'][:36])
