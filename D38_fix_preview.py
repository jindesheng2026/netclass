# -*- coding: utf-8 -*-
import os, sys, sqlite3, json, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
con.row_factory=sqlite3.Row
IMG=re.compile(r'【IMG:([^】]+)】')

def show(qid):
    d=con.execute('select * from questions where id=?',(qid,)).fetchone()
    print('='*70); print('#%d rid%s [%s]'%(qid,d['resource_id'],d['qtype']))
    print('STEM:',repr(d['stem']))
    print('OPTS:',repr(d['options']))
    print('ANS :',repr(d['answer']))
    print('ANA :',repr(d['analysis']))
    print('IMG :',d['images'])

for q in (2140742,1873639): show(q)
con.close()
