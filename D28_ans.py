# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
par=re.compile(r'[（(]([^（）()]{2,80})[)）]')
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
sep=re.compile(r'[；;，,、①②③④⑤⑥⑦⑧⑨\n]')
n=0
for q in db.execute("SELECT id,answer,analysis,pickable FROM questions WHERE pickable=1"):
    a=q['answer'] or ''
    segs=[s for s in par.findall(a) if s.count('=')>=2 and glue.search(s) and not sep.search(s)]
    if segs:
        print(f"#{q['id']} answer={a[:80]}")
        for s in segs: print('   (',s,')')
        n+=1
        if n>=15: break
db.close()
