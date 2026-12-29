# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
# 斜体拉丁字母后紧跟 / （拍平碎片）：𝑥 / 、𝑎 / 等
frag=re.compile(r'[𝐀-𝑿𝒂-𝒛𝒹-𝒿]/')
def hits(t): return frag.findall(t or '')
rows=db.execute("SELECT id,stem,analysis FROM questions WHERE resource_id=736603").fetchall()
print('本卷题数',len(rows))
n=0
for r in rows:
    h=hits(r['stem'])+hits(r['analysis'])
    if h:
        n+=1
        print('#%d 碎片%d %s'%(r['id'],len(h),(r['stem'] or '')[:60].replace('\n','/')))
print('本卷含碎片题',n)
db.close()
