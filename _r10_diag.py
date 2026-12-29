# -*- coding: utf-8 -*-
import sqlite3, re, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
sep = re.compile(r'\s\|\s|\s\||\|\s')
def is_row(ln):
    s=(ln or '').strip()
    if s.count('|')<2: return False, "竖线<2"
    if s.startswith('|'): return True, "首|"
    if s.endswith('|'): return True, "尾|"
    if sep.search(s): return True, "空格|"
    return False, "紧贴"
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=900)
for qid in (9896,):
    row=c.execute("SELECT analysis FROM questions WHERE id=?",(qid,)).fetchone()
    for ln in row[0].split("\n"):
        ok, why = is_row(ln)
        if ln.count('|')>=2:
            print(ok, why, "|", ln[:70])
c.close()
