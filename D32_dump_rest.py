# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
ids=[22293,88693,131946,459657,534508,1084225,1087603,1189696,1202974,1203598,1203619,1256707,1256751,1266571,1270145,1281645,1282855,1285768,1290580,1290602,1645164,1648601,1680965,1723515,1726313,1744340,1883417,1914494,2144536,2151688]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
for qid in ids:
    q=db.execute("SELECT resource_id,qtype,answer,analysis,stem FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print('### #%d NF'%qid); continue
    rid,qt,ans,ana,stem=q
    print('### #%d rid%s %s ans=[%s]'%(qid,rid,qt,ans))
    print('STEM:',repr(stem))
    print('ANA :',repr((ana or '')[:160]))
    print()
db.close()
