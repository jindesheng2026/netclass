# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, glob, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
bk=sorted(glob.glob(os.path.join(config.DATA_DIR,'backup','d35_*')))[-1]
files=glob.glob(os.path.join(bk,'*.json'))
print('备份目录',bk,'文件数',len(files))
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
mism=0; checked=0
for f in files:
    old=json.load(open(f,encoding='utf-8'))
    qid=old['id']
    cur=w.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not cur: print('!! 缺题',qid); mism+=1; continue
    for col in ('answer','analysis','options','images','qtype','has_answer'):
        if str(old[col])!=str(cur[col]):
            print('!! 字段改动',qid,col); mism+=1
    checked+=1
print('核验题',checked,'非题干字段改动',mism)
log=w.execute("SELECT COUNT(*) FROM q_review_log WHERE code='D35-FIX'").fetchone()[0]
arch=w.execute("SELECT COUNT(*) FROM _pool_del_bak_full WHERE src='D35'").fetchone()[0]
print('留痕 D35-FIX',log,'归档 D35',arch)
b={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
   'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
   'golden':w.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
   'answers':w.execute("SELECT COUNT(*) FROM answers").fetchone()[0],
   'manual':w.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]}
print('基线',b)
for qid in (2135451,2136100,1325759,1684476):
    q=w.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    print('#%d 尾:%s'%(qid,repr(q['stem'][-60:])))
w.close()
