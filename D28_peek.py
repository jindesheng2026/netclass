# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
rows=db.execute("SELECT id,seq,qtype,stem,analysis,answer,pickable FROM questions WHERE resource_id=735246 ORDER BY seq").fetchall()
print('rid735246 在库题',len(rows))
for q in rows:
    s=q['stem'] or ''
    # 找粘连点：=数字 后直接接变量
    m=re.search(r'=\s*[0-9\-–﹣.]+\s*[xyzabc]\s*=',s)
    flag='粘' if m else '  '
    print(f"{flag} #{q['id']} seq{q['seq']} {q['qtype']} ans={q['answer']} pick={q['pickable']}")
    print('   stem:',s[:110])
db.close()
