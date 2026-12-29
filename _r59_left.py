# -*- coding: utf-8 -*-
import sqlite3, re, os
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
def t(s): return sorted(re.findall(r'[−\-±≤≥<>]?[0-9A-Za-zπ√]+',s))
n=0; left=[]
for (a,) in c.execute("SELECT answer FROM questions WHERE has_answer=1 AND length(COALESCE(answer,''))>3"):
    a=a or ""; zh=len(re.findall(r'[\u4e00-\u9fff]',a))
    if "/" in a and "或" in a and zh/len(a)<0.3:
        p=[x.strip() for x in a.split("/") if x.strip()]
        if len(p)==2 and "或" in p[0] and t(p[0])==t(p[1]):
            n+=1; left.append(a)
print("A类残留:",n)
for x in left: print(" ",repr(x))
c.close()
