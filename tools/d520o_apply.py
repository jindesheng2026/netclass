# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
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
        break
    return o
def residual(x):
    if TAG.search(x) or CHAP.search(x) or CHAP_LOOSE.search(x): return True
    return False
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
fixed=0; keep=0; drop=0; bak=[]; opt_bak=[]
findings=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list) or len(opts)<2: continue
    new=[strip_opt(str(o or "")) for o in opts]
    if any(not x.strip() for x in new):
        # 抽空出池
        findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"opt_bad","sev":1,
            "detail":"第4选项整段为栏目残文，选项本体抽空，题面不可用"})
        bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520o_opt_bad",ts))
        drop+=1; continue
    if new==[str(x or "") for x in opts]: continue
    if any(residual(x) for x in new):
        keep+=1; continue
    # 剥净修复
    con.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(new,ensure_ascii=False),r["id"]))
    con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='opt_resid'",(r["id"],))
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520o_opt_strip",ts))
    opt_bak.append((r["id"],r["resource_id"],r["options"],json.dumps(new,ensure_ascii=False)))
    fixed+=1
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520o_opt")
con.commit()
print("修复清标",fixed,"保留留档",keep,"抽空出池",drop)
with open(os.path.join(ROOT,"data","export","d520o_opt_strip.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","old_options","new_options"])
    for b in opt_bak: w.writerow(b)
con.close()
