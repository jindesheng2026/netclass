# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db"); ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
smap=qa._subject_map(con)
rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    if any(x[0]=="stem_pure_shell" for x in qa.check_q(d)): hit.append(r)

def media_n(rid):
    p=os.path.join(ROOT,"data","media",str(rid))
    return len(os.listdir(p)) if os.path.isdir(p) else -1

drop=[]; hold=[]
for r in hit:
    n=media_n(r["resource_id"])
    ans=(r["answer"] or "").strip(); ana=(r["analysis"] or "").strip()
    vol=con.execute("SELECT COUNT(*) c, SUM(CASE WHEN stem GLOB '*[一-龥]*' THEN 1 ELSE 0 END) h FROM questions WHERE resource_id=?",(r["resource_id"],)).fetchone()
    # 图文双丢、源卷不可定位、卷内仅残片 → 出池；rid 有未引图 → 留档回源
    if n<=0:
        drop.append(r)
    else:
        hold.append(r)
print("出池候选(rid无图,图文双丢) %d 条:"%len(drop))
for x in drop: print("  #%d rid=%s [%s|%s] ans=%s 卷内%s题"%(x["id"],x["resource_id"],x["qtype"],smap.get(x["resource_id"],"?"),"有" if (x["answer"] or "").strip() else "空",con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=?",(x["resource_id"],)).fetchone()["c"]))
print("留档(rid有未引图) %d 条:"%len(hold))
for x in hold: print("  #%d rid=%s 文件%d [%s] ans=%s"%(x["id"],x["resource_id"],media_n(x["resource_id"]),x["qtype"],"有" if (x["answer"] or "").strip() else "空"))

if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for x in drop:
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (x["id"],x["resource_id"],x["stem"],x["answer"],x["analysis"],"stem_pure_shell_drop",tn))
        con.execute("UPDATE questions SET pickable=0 WHERE id=?",(x["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1""",
        (x["id"],x["resource_id"],"stem_pure_shell",1,"题干纯空壳残片：图文双丢、源卷不可定位，不可重建","qa","d521-i"))
    for x in hold:
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1""",
        (x["id"],x["resource_id"],"stem_pure_shell",2,"题干纯空壳残片；rid目录有未绑定题图，正文可能在图内，回源看图链路留档","qa","d521-i"))
    con.commit()
    print("已出池",len(drop)," 留档挂标",len(hold))
con.close()
