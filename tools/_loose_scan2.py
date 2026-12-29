# -*- coding: utf-8 -*-
import os, sqlite3, re, sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\jin\netclass\data\media"
loose=set(x for x in os.listdir(p) if not x.isdigit() and os.path.isfile(os.path.join(p,x)))
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur=con.cursor()
pat=re.compile(r"[A-Za-z0-9_\-]+\.(?:png|wmf|jpe?g|gif)", re.I)
seen=set(); n=0
for stem,ana,opt in cur.execute("select stem,analysis,options from questions"):
    n+=1
    for t in (stem,ana,opt):
        if t: seen.update(pat.findall(t))
hit=seen & loose
print("扫描题数", n, "文本中出现文件名", len(seen), "与散落文件交集", len(hit))
print("样例", list(hit)[:10])
