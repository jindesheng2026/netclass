# -*- coding: utf-8 -*-
import sqlite3, os, fitz, re
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
qid=1861632
q=con.execute("SELECT q.*,r.path FROM questions q LEFT JOIN resources r ON q.resource_id=r.id WHERE q.id=?",(qid,)).fetchone()
print('rid',q['resource_id'],'seq',q['seq'],'path',q['path'])
print('STEM:',q['stem'])
print('ANA :',q['analysis'])
print('IMG:',re.findall(r'【IMG:([^】]*)】',(q['stem'] or '')+(q['analysis'] or '')))
doc=fitz.open(q['path'])
print('页数',doc.page_count)
# 找含题号关键词“友好解”的页
for i,pg in enumerate(doc):
    t=pg.get_text()
    if '友好解' in t:
        print('命中页',i+1)
con.close()
