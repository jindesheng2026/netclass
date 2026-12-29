# -*- coding: utf-8 -*-
import sqlite3, re, os
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
def grade_of(p):
    p=p or ''
    if re.search(r'七年级|初一|7下|7上|七下|七上|7年级',p): return '七'
    if re.search(r'八年级|初二|8下|8上|八下|八上|8年级',p): return '八'
    if re.search(r'九年级|初三|9下|9上|九下|九上|9年级',p): return '九'
    return 'x'
c=sqlite3.connect(DB)
rows=c.execute("SELECT id,path,subject,stage FROM resources WHERE stage='初中' AND subject='数学'").fetchall()
from collections import Counter
gc=Counter(); rc=Counter()
qcnt=Counter()
for rid,p,sub,stage in rows:
    g=grade_of(p); gc[g]+=1; rc[g]+=1
    n=c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=?",(rid,)).fetchone()[0]
    qcnt[g]+=n
print('卷数:',dict(gc))
print('题量:',dict(qcnt))
# 未标年级的样例
un=[p for rid,p,_,_ in rows if grade_of(p)=='x'][:10]
print('未标年级样例:')
for p in un: print('  ',p)
c.close()
