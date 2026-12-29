# -*- coding: utf-8 -*-
import sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.row_factory=sqlite3.Row
# 看既有科学记数法题答案里上标用什么写法：Unicode 上标 / ^ 记法 / 裸数字
rows=c.execute("""SELECT id,answer,stem FROM questions WHERE qtype='solve'
 AND (answer LIKE '%10⁸%' OR answer LIKE '%10^%' OR answer LIKE '%×10%')
 LIMIT 12""").fetchall()
import re
for r in rows:
    print(r['id'], '|', (r['answer'] or '')[:40])
print("---- 含 Unicode 上标计数 ----")
for u in ['⁸','³','¹¹','²','⁴','⁵','⁶','⁷','⁹','¹⁰']:
    n=c.execute("SELECT COUNT(*) n FROM questions WHERE answer LIKE ?",('%'+u+'%',)).fetchone()['n']
    print(u,n)
c.close()
