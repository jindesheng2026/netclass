# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 同 rid734955 点拨题干题
for q in db.execute("SELECT id,seq,qtype,stem,answer,pickable FROM questions WHERE resource_id=734955 ORDER BY seq"):
    s=q['stem'] or ''
    if re.search(r'勾股结合|旋转构造|证相似|多解验证|线段关系|综合应用',s) or len(s)<50:
        print(f"#{q['id']} seq{q['seq']} {q['qtype']} pick={q['pickable']} ans={q['answer']} | {s[:70]}")
print('\n#1905626 重复副本（同解析/同答案）')
for q in db.execute("SELECT id,resource_id,qtype,stem,pickable FROM questions WHERE analysis LIKE '%CE = 2%' OR analysis LIKE '%△ ABC∽△DEC%'"):
    print(f"#{q['id']} rid{q['resource_id']} {q['qtype']} pick={q['pickable']} | {(q['stem'] or '')[:50]}")
db.close()
