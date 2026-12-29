# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
DRY=os.environ.get("DRY","1")=="1"
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九十]+|巩固训练|题组\s*[0-9一二三四五六七八九十]+|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
CHAP=re.compile(r"\s\d+(?:[.．·]\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
CHAP_LOOSE=re.compile(r"\s\d+[.．·]\d+\s*《?[一-龥][一-龥【】IMG]*")
def strip_opt(o):
    o=o or ""
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        m=CHAP.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        m=CHAP_LOOSE.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
def residual(x): return bool(TAG.search(x) or CHAP.search(x) or CHAP_LOOSE.search(x))

con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.options,q.answer FROM quality_flags f
  JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='opt_resid' AND q.pickable=1 ORDER BY q.id""").fetchall()
fixed,keep,drop=[],[],[]
HOLD={2094769}  # 题干分式/√塌陷、A/B选项数值塌陷，整题塌陷留档
for r in rows:
    if r["id"] in HOLD: keep.append((r,"整题塌陷HOLD")); continue
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: keep.append((r,"选项JSON坏")); continue
    new=[strip_opt(str(o or "")) for o in opts]
    if any(not x.strip() for x in new): drop.append(r); continue
    if any(residual(x) for x in new): keep.append((r,"仍残文")); continue
    if new==[str(x or "") for x in opts]: keep.append((r,"无变化")); continue
    fixed.append((r,opts,new))
print("可修",len(fixed)," 留档",len(keep)," 抽空",len(drop))
for r,o,n in fixed:
    print("  #%d"%r["id"]); [print("    -%s -> %s"%(a,b)) for a,b in zip(o,n)]
con.close()

if DRY: print("\n[DRY]"); sys.exit(0)
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
for r,opts,new in fixed:
    con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                (r["id"],r["rid"],None,r["answer"],None,"opt_resid_trim",ts))
    con.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(new,ensure_ascii=False),r["id"]))
    con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='opt_resid'",(r["id"],))
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
      VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,active=1""",
      (r["id"],r["rid"],"opt_resid_trim",0,"选项尾部章节名/课堂练习/页脚图残文截断，选项正文保留","qa","d521-k"))
con.commit()
print("写库修复",len(fixed))
con.close()
