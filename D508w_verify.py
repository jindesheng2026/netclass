# -*- coding: utf-8 -*-
import os,sqlite3,re,sys,json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
DROP={'p27548_p3_7.png','p27548_p3_6.png','p27548_p4_4.png','p27548_p18_5.png','p27548_p18_4.png','p27548_p18_6.png'}
for qid in [1291575,1291572,1291578]:
    q=c.execute('SELECT stem,analysis,answer,images,has_answer FROM questions WHERE id=?',(qid,)).fetchone()
    blob=(q['stem'] or '')+'\n'+(q['analysis'] or '')+'\n'+(q['images'] or '')
    left=[d for d in DROP if d in blob]
    print('='*60,qid,'ha',q['has_answer'],'残留广告图',left or '无')
    print('  IMG字段',q['images'])
    print('  ANS',repr(q['answer']))
    print('  ANA尾:',(q['analysis'] or '')[-70:].replace('\n',' '))
c.close()
