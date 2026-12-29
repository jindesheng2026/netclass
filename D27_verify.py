# -*- coding: utf-8 -*-
import sqlite3, os, sys, glob, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
bk=sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d27_*')))[-1]
print('备份目录',os.path.basename(bk),'JSON',len(glob.glob(os.path.join(bk,'*.json'))))
print('留痕 D27-FIX',db.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D27-FIX'").fetchone()[0])
print('留痕 D27-DEL',db.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D27-DEL'").fetchone()[0])
print('归档 D27-WMFIMG',db.execute("SELECT COUNT(*) FROM _pool_del_bak_full WHERE src='D27-WMFIMG'").fetchone()[0])
q=db.execute("SELECT stem,analysis,answer,options FROM questions WHERE id=1729264").fetchone()
print('\n#1729264 复核:')
print(' stem:',q['stem']); print(' ans:',q['answer'],'opts:',q['options'])
print(' 解析含7:', '＝7' in (q['analysis'] or ''))
db.close()
