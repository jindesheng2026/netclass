# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, datetime
ROOT=r"E:\jin\netclass"; MED=os.path.join(ROOT,"data","media"); DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
FIX={2123933,2123934,2126443,2123937,2171544}
TAG=re.compile(r"题型\s*[一二三四五六七八九十0-9]+|巩固训练|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|能力提升|拓展提升|例题|第\s*\d+\s*题|\d{2,3}．已知")
IMG=re.compile(u"【IMG:([^】]*)】")
def strip(o):
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=con.execute("SELECT id,resource_id,options FROM questions WHERE id IN (%s)"%",".join(str(x) for x in FIX)).fetchall()
fixed=[]
for r in rows:
    opts=json.loads(r["options"] or "[]")
    new=[strip(str(o or "")) for o in opts]
    # 落地核验：剥后 IMG 闭合且文件在
    ok=True
    for o in new:
        for fn in IMG.findall(o):
            if not os.path.exists(os.path.join(MED,str(r["resource_id"]),fn)): ok=False
        if "【IMG:" in o and "】" not in o: ok=False
    if new==[str(x or "") for x in opts]: continue
    fixed.append((r,opts,new,ok))
print("可修",len(fixed))
for r,opts,new,ok in fixed:
    print("  #%d 落地=%s"%(r["id"],ok))
    for a,b in zip(opts,new):
        if a!=b: print("    -%s -> %s"%(repr(a[:45]),repr(b[:45])))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r,opts,new,ok in fixed:
        if not ok: continue
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],None,None,None,"opt_resid_trim2",tn))
        con.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(new,ensure_ascii=False),r["id"]))
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='opt_resid'",(r["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,active=1""",
        (r["id"],r["resource_id"],"opt_resid_trim",0,"选项尾部题型标题/题号残文截断，选项正文与图保留","qa","d521-o"))
    con.commit()
    print("已写库",len([x for x in fixed if x[3]]))
con.close()
