# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
DB=os.path.join(ROOT,"data","app.db"); ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=con.execute("SELECT id,resource_id,qtype,answer,stem FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"^\\s*【(知识点|考点|难度|专题|详解|解答|分析|点评|方法|思路|点拨|标注)")
ANL=re.compile(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|点评|【分析|【解答|【详解")
STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
JUDGE=re.compile(u"^(正确|错误|对|错|√|×|T|F|true|false)$",re.I)
active={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
hold=[];mis=[]
for r in rows:
    a=r["answer"] or ""; b=body(a)
    if not b or IMG.sub("",a).strip()=="": continue
    if TAG.match(a) or ANL.search(a): continue
    if a.count("(")+a.count("（")!=a.count(")")+a.count("）"): continue
    if r["qtype"] not in ("fill","solve"): continue
    if r["id"] in active: continue
    if JUDGE.match(b): mis.append((r["id"],r["resource_id"],b))
    else: hold.append((r["id"],r["resource_id"],b[:30]))
print("ha_hold_review 存疑",len(hold)," qtype_misjudge 判断词",len(mis))
for x in mis: print("  错挂 #%d %s"%(x[0],x[2]))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for qid,rid,b in hold:
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1""",
        (qid,rid,"ha_hold_review",2,"ha=0 答案字段有值存疑(半截/点拨串入/概念叙述)，未达闸留档","qa","d521"))
    for qid,rid,b in mis:
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1""",
        (qid,rid,"qtype_misjudge",2,"题型错挂:判断词答案出现在fill/solve","qa","d521"))
    con.commit()
    print("已挂标",len(hold)+len(mis))
con.close()
