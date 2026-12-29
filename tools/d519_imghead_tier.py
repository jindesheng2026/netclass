# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
HEAD=re.compile(r'【IMG:([^】\n]*)')
ok=re.compile(r'【IMG:[^】\n]{1,160}】')
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
both=[]; single=[]
for r in rows:
    fields={f:(r[f] or "") for f in ("stem","options","answer","analysis")}
    tot_head=sum(v.count("【IMG:") for v in fields.values())
    if tot_head==0: continue
    tot_ok=sum(len(ok.findall(v)) for v in fields.values())
    bad_n=tot_head-tot_ok
    if bad_n<=0: continue
    if tot_ok>0: both.append((r["id"],r["resource_id"],r["qtype"],tot_ok,bad_n))
    else: single.append((r["id"],r["resource_id"],r["qtype"],bad_n))
print("双段叠加(前段已闭合+残片断头):",len(both))
print("单段漏图(无任何闭合标记):",len(single))
print("\n-- 单段漏图样例 --")
for x in single[:20]: print("  #%d rid=%s [%s] 断头=%d"%x)
print("\n-- 双段样例 --")
for x in both[:10]: print("  #%d rid=%s [%s] 闭合=%d 断头=%d"%x)
con.close()
