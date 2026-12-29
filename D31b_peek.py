# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
ids=[1064934,1064936,1250977,1247508,1740049,1738708,1740764,1740765,1711726,1737629,2189020,2100540,1785884,2182581]
for i in ids:
    q=db.execute("SELECT id,resource_id,qtype,seq,stem,options,answer,analysis,has_answer FROM questions WHERE id=?",(i,)).fetchone()
    if not q: print(i,'NF'); continue
    print('='*70)
    print('#%d rid%d [%s] seq=%s ans=[%s]'%(q['id'],q['resource_id'],q['qtype'],q['seq'],q['answer']))
    print('STEM:',(q['stem'] or '').replace(chr(10),' '))
    print('OPT:',(q['options'] or '').replace(chr(10),' ')[:200])
    print('ANA:',(q['analysis'] or '').replace(chr(10),' ')[:200])
db.close()
