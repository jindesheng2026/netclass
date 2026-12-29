# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
print('total',con.execute('SELECT COUNT(*) FROM questions').fetchone()[0])
for c in ('pickable','is_final','has_answer'):
    print(c, con.execute(f'SELECT COUNT(*) FROM questions WHERE {c}=1').fetchone()[0])
n=con.execute("SELECT COUNT(*) FROM questions WHERE analysis IS NOT NULL AND length(analysis)>10").fetchone()[0]
print('带解析>10字',n)
rx=re.compile(r'\{[a-z]\s*=')
rows=con.execute("SELECT id,resource_id,stem,analysis,qtype,answer FROM questions WHERE analysis IS NOT NULL AND length(analysis)>10").fetchall()
hit=0
for qid,rid,stem,ana,qtype,ans in rows:
    if rx.search(ana or ''): hit+=1
print('粗正则花括号碎片命中',hit)
con.close()
