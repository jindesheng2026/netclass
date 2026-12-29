# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, re, datetime
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
def toks(s): return sorted(re.findall(r'[−\-±≤≥<>]?[0-9A-Za-zπ√]+', s))

APPLY="--apply" in sys.argv
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
c.execute("""CREATE TABLE IF NOT EXISTS _r52_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)""")
rows=c.execute("""SELECT q.id,q.answer FROM questions q
 WHERE q.has_answer=1 AND length(COALESCE(q.answer,''))>3""").fetchall()

ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
ok=[]; skip=[]
for qid,ans in rows:
    ans=ans or ""
    zh=len(re.findall(r'[\u4e00-\u9fff]',ans))
    if not ("/" in ans and "或" in ans and zh/len(ans)<0.3): continue
    parts=[x.strip() for x in ans.split("/") if x.strip()]
    if len(parts)!=2 or "或" not in parts[0] or toks(parts[0])!=toks(parts[1]): continue
    new=parts[0]
    if not re.search(r'[0-9A-Za-z]',new):
        skip.append((qid,ans,new)); continue
    ok.append((qid,ans,new))

print("可去重:",len(ok),"  跳过残题:",len(skip))
for s in skip: print("SKIP",s)
for x in ok[:8]: print("  ",x[0],"|",x[1],"=>",x[2])

if APPLY:
    for qid,old,new in ok:
        c.execute("INSERT INTO _r52_bak VALUES(?,?,?,?,?)",(qid,"answer",old,new,ts))
        c.execute("UPDATE questions SET answer=? WHERE id=?",(new,qid))
    c.commit(); print("\nAPPLIED",len(ok),"条")
else:
    print("\nDRY RUN（--apply 写库）")
c.close()
