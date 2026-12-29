# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, datetime, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa, img_guard
DB=os.path.join(ROOT,"data","app.db"); ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
heads=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(d["resource_id"],"")
    try: res=qa.check_q(d)
    except Exception: continue
    if any(f=="img_head" for f,_,_ in res): heads.append(r)
IMG=re.compile(u"【IMG:([^】]*)】")
def fns_ok(rid,text):
    for f in IMG.findall(text or ""):
        if not os.path.exists(os.path.join(ROOT,"data","media",str(rid),f)): return False,f
    return True,""
HEAD=re.compile(u"【IMG:")
def still_head(text):
    for m in HEAD.finditer(text or ""):
        seg=text[m.start():]
        if u"】" not in seg[:80]: return True
    return False
close_q=[]; lost_q=[]; changes={}
for r in heads:
    mdir=os.path.join(ROOT,"data","media",str(r["resource_id"]))
    patch={}; ok_all=True; has_head=False
    for f in ("stem","options","answer","analysis"):
        v=r[f]
        if not v or u"【IMG:" not in v: continue
        nv,k=img_guard.close_heads(v,mdir)
        if still_head(nv): has_head=True
        if not k: continue
        good,bad=fns_ok(r["resource_id"],nv)
        if not good: ok_all=False; continue
        if nv!=v: patch[f]=nv
    if patch and ok_all:
        close_q.append(r["id"]); changes[r["id"]]=patch
    elif has_head:
        lost_q.append(r["id"])
print("可闭合写回",len(close_q)," 未闭合留档",len(lost_q))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for qid in close_q:
        r=con.execute("SELECT id,resource_id,stem,answer,analysis,options FROM questions WHERE id=?",(qid,)).fetchone()
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"img_head_close",tn))
        for f,v in changes[qid].items():
            con.execute("UPDATE questions SET %s=? WHERE id=?"%f,(v,qid))
    # 13 未闭合挂留档标
    for qid in lost_q:
        rr=con.execute("SELECT resource_id FROM questions WHERE id=?",(qid,)).fetchone()
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1""",
        (qid,rr["resource_id"],"img_head_unfixed",2,"断头IMG文件名被切，目录前缀找回失败，真缺图留档","qa","d521"))
    con.commit()
    print("已写回",len(close_q)," 挂留档",len(lost_q))
con.close()
