# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa, img_guard
MED=os.path.join(ROOT,"data","media")
DB=os.path.join(ROOT,"data","app.db")
IMG_OK=re.compile(r'【IMG:([^】\n]{1,160})】')
HEAD=re.compile(r'【IMG:([^】\n]{0,160})')
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
closed=[]; residual=[]
for r in rows:
    an=r["analysis"] or ""
    if "【IMG:" not in an: continue
    if len(HEAD.findall(an))<=len(IMG_OK.findall(an)): continue
    d=os.path.join(MED,str(r["resource_id"]))
    nv,k=img_guard.close_heads(an,d)
    remain=len(HEAD.findall(nv))-len(IMG_OK.findall(nv))
    if remain>0:
        residual.append(r); continue
    # 闭合后文件存在性复核
    miss=[fn for fn in IMG_OK.findall(nv) if not os.path.exists(os.path.join(d,fn))]
    if miss:
        residual.append(r); continue
    closed.append((r,nv))
# 备份
for r,nv in closed:
    con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520g_imghead",ts))
for r in residual:
    con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520g_resid",ts))
# 闭合写回
for r,nv in closed:
    con.execute("UPDATE questions SET analysis=? WHERE id=?",(nv,r["id"]))
# 残留挂 sev2 留档
findings=[{"qid":r["id"],"rid":r["resource_id"],"flag":"img_head_unfixed","sev":2,
           "detail":"解析断头 IMG 图磁盘缺失(t段未落地)：%s"%(HEAD.search(r["analysis"] or "").group(1) if HEAD.search(r["analysis"] or "") else "")}
          for r in residual]
qa.save(con,findings,source="d520g_imghead")
con.commit()
# 导出清单
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d520g_closed.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","action"])
    for r,nv in closed: w.writerow([r["id"],r["resource_id"],"closed"])
    for r in residual: w.writerow([r["id"],r["resource_id"],"residual"])
print("闭合写回:",len(closed)," 残留留档:",len(residual))
con.close()
