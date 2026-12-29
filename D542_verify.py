# -*- coding: utf-8 -*-
import os,sys,sqlite3,json
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
c=sqlite3.connect(config.DB_PATH); c.row_factory=sqlite3.Row
QIDS=[1964468,1946729,1948655,1963841,1947403,1291498,1947259,1949192,1245638,1921192,1898926]
for qid in QIDS:
    q=c.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    print('='*60); print(qid,'qtype',q['qtype'],'images',q['images'])
    print('  ANS:',repr(q['answer']))
    print('  STEM:',q['stem'][:80].replace('\n',' / '))
    # 校验 images 文件存在
    for fn in json.loads(q['images']):
        fp=os.path.join('data','media',str(q['resource_id']),fn)
        print('   ',fn,os.path.exists(fp),os.path.getsize(fp) if os.path.exists(fp) else '-')
# 日志条数
n=c.execute("SELECT count(*) c FROM q_review_log WHERE uid='d542'").fetchone()['c']
print('\nD542 日志条数:',n)
c.close()
