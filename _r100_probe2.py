# -*- coding: utf-8 -*-
import sqlite3, os, re
DB=os.path.join(r"E:\jin\netclass","data","app.db")
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

rows=cur.execute("SELECT id,path,name,ext FROM resources WHERE stage='初中' AND subject='数学' LIMIT 25").fetchall()
for r in rows:
    print(r["id"], os.path.basename(r["path"] or "")[:55])

# 年级关键词归集
def grade(p):
    p=p or ""
    if re.search(r"七年级|初一|7下|7上|七下|七上|7年级|七年级",p): return "七年级"
    if re.search(r"八年级|初二|8下|8上|八下|八上|8年级",p): return "八年级"
    if re.search(r"九年级|初三|9下|9上|九下|九上|9年级",p): return "九年级"
    return "未标年级"

print("\n== 初中数学资源按年级 ==")
res=cur.execute("SELECT id,path FROM resources WHERE stage='初中' AND subject='数学'").fetchall()
from collections import Counter
gc=Counter(); gres={}
for r in res:
    g=grade(r["path"]); gc[g]+=1; gres.setdefault(g,[]).append(r["id"])
for g,n in gc.most_common(): print("  ",g,n)

print("\n== 初中数学题量按年级 ==")
for g,ids in gres.items():
    if not ids: continue
    ph=",".join("?"*len(ids))
    n=cur.execute(f"SELECT COUNT(*) FROM questions WHERE resource_id IN ({ph})",ids).fetchone()[0]
    pick=cur.execute(f"SELECT COUNT(*) FROM questions WHERE resource_id IN ({ph}) AND pickable=1",ids).fetchone()[0]
    fin=cur.execute(f"SELECT COUNT(*) FROM questions WHERE resource_id IN ({ph}) AND is_final=1",ids).fetchone()[0]
    ha=cur.execute(f"SELECT COUNT(*) FROM questions WHERE resource_id IN ({ph}) AND has_answer=1",ids).fetchone()[0]
    print(f"  {g}: total {n} pick {pick} fin {fin} ha {ha}")
con.close()
