# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 同 rid736497 全题
print('--- rid736497 全题 ---')
for q in db.execute("SELECT id,seq,qtype,stem,answer,pickable FROM questions WHERE resource_id=736497 ORDER BY seq"):
    print('#%d seq%s %s pick=%s ans=%s | %s'%(q['id'],q['seq'],q['qtype'],q['pickable'],q['answer'],(q['stem'] or '')[:70]))
# 副本：解析含 m²−2=2
print('\n--- 解析 m²−2=2 副本 ---')
for q in db.execute("SELECT id,resource_id,qtype,stem,answer,pickable FROM questions WHERE analysis LIKE '%m²−2=2%' OR analysis LIKE '%m^2%−2=2%'"):
    print('#%d rid%s %s pick=%s ans=%s | %s'%(q['id'],q['resource_id'],q['qtype'],q['pickable'],q['answer'],(q['stem'] or '')[:60]))
db.close()
