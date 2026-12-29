# -*- coding: utf-8 -*-
import sqlite3, os, json
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

print("=== 6 题 options 改动 ===")
for r in c.execute("SELECT id,old,new FROM _p07_bak WHERE field='options'"):
    print("id",r['id']); print("  OLD:",str(r['old'])[:160]); print("  NEW:",str(r['new'])[:160])

print("\n=== 4 题 analysis 改动 ===")
for r in c.execute("SELECT id,old,new FROM _p07_bak WHERE field='analysis'"):
    print("id",r['id']); print("  OLD:",str(r['old'])[:120]); print("  NEW:",str(r['new'])[:120])

# 589 题选项结构体检
ids=[r['id'] for r in c.execute("SELECT DISTINCT id FROM _p07_bak WHERE field='opts_bad'")]
ph=",".join("?"*len(ids))
rows=c.execute(f"SELECT id,options,answer,stem FROM questions WHERE id IN ({ph})",ids).fetchall()
import re
stat={"parse_fail":0,"not_list":0,"opt_count":{},"has_img":0,"long":0,"clean":0}
samples={"bad":[],"clean":[]}
for r in rows:
    try:
        opts=json.loads(r['options'] or "[]")
    except Exception:
        stat["parse_fail"]+=1
        if len(samples["bad"])<8: samples["bad"].append((r['id'],"解析失败",r['options'][:80]))
        continue
    if not isinstance(opts,list):
        stat["not_list"]+=1; continue
    n=len(opts); stat["opt_count"][n]=stat["opt_count"].get(n,0)+1
    txt=" ".join(str(o) for o in opts)
    if "【IMG:" in txt: stat["has_img"]+=1
    if any(len(str(o))>60 for o in opts): stat["long"]+=1
    # 粗判干净：4 个选项、无 IMG、每项 ≤30 字
    clean = n==4 and "【IMG:" not in txt and all(len(str(o).strip())>0 and len(str(o))<=30 for o in opts)
    if clean:
        stat["clean"]+=1
        if len(samples["clean"])<10: samples["clean"].append((r['id'],[str(o)[:24] for o in opts],str(r['answer'])))
    else:
        if len(samples["bad"])<12: samples["bad"].append((r['id'],n,txt[:90]))
print("\n=== 结构体检 ===")
for k,v in stat.items(): print(" ",k,v)
print("\n--- 干净样本(疑似误伤) ---")
for x in samples["clean"]: print(x)
print("\n--- 异常样本 ---")
for x in samples["bad"]: print(x)
c.close()
