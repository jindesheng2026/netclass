# -*- coding: utf-8 -*-
"""D518 答案卷整卷误切：备份 _d518_bak + sev1 出池 + 置 is_answer_key。DRY=1 清单；DRY=0 写库。"""
import sqlite3, os, sys, time, re, csv, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
DRY = os.environ.get("DRY", "1") == "1"
sys.path.insert(0, ROOT)
import qa

ANSWER_VOL=re.compile(u'(答案版|参考答案|教师版|答案卷|answer[_ ]?key|\\-答案|_答案|答案$|答案\\.|key\\.pdf|answer\\.pdf)',re.I)
EXCLUDE=re.compile(u'及答案|和答案|含答案|附答案|有答案|答案详解|答案解析|详解答案|答案与解析')
BLANK=re.compile(u'（\\s*）|\\(\\s*\\)|_{2,}|＿{2,}|□')
JUDGE=re.compile(u'判断对错|判断正误|对\\s*错|正确|错误')
LBL=re.compile(u'[A-DＡ-Ｄ][．.、]')
QM=re.compile(u'[？?]')
IMPER=re.compile(u'请|把|将|填|选|判断|计算|求|画|作|连线|比较|选择|数一数|看一看|圈|涂|分一|列式|证明|化简|估算|填空|列式计算|解答|写出|标出|连一连|口算|竖式|直接写得数|读一|说一|阅读|材料')

if DRY:
    con=sqlite3.connect("file:%s?mode=ro"%DB,uri=True)
else:
    con=sqlite3.connect(DB,timeout=120); con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row

rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
by=collections.defaultdict(list)
for r in rows: by[r["resource_id"]].append(r)
meta={r[0]:r for r in con.execute("SELECT id,name,is_answer_key,subject,grade FROM resources")}

vol_rids=set(); findings=[]; qcnt=collections.Counter()
for rid,rs in by.items():
    m=meta.get(rid)
    if not m: continue
    name=m["name"] or ""; t=len(rs)
    if t<3: continue
    if not ANSWER_VOL.search(name) or EXCLUDE.search(name): continue
    ans=sum(1 for r in rs if (r["answer"] or "").strip())
    anl=sum(1 for r in rs if len((r["analysis"] or "").strip())>=30)
    if ans/t>0.05 or anl/t>0.05: continue
    sig=0
    for r in rs:
        st=(r["stem"] or "").strip(); op=(r["options"] or "").strip("[] ").strip("'\"")
        if any([BLANK.search(st),JUDGE.search(st),LBL.search(st),QM.search(st),IMPER.search(st),op,r["qtype"]=="choice"]): sig+=1
    if sig/t<=0.10:
        vol_rids.add(rid)
        for r in rs:
            qcnt[r["qtype"]]+=1
            findings.append({"qid":r["id"],"rid":rid,"flag":"answer_key_vol","sev":1,
                "detail":"答案卷整卷误切：题干为标准答案段（选择答案串/填空答案/简答答案），无考题题干，不可作试题入库"})

print("答案卷:",len(vol_rids),"卷  题:",len(findings)," qtype:",dict(qcnt.most_common()))
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d518_ansvol_block.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","stem_head"])
    for x in findings:
        r=con.execute("SELECT stem,qtype FROM questions WHERE id=?",(x["qid"],)).fetchone()
        w.writerow([x["qid"],x["rid"],r["qtype"],(r["stem"] or "").replace("\n"," ")[:50]])

if DRY:
    con.close(); sys.exit(0)

ts=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
for x in findings:
    r=con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(x["qid"],)).fetchone()
    con.execute("INSERT INTO _d518_bak VALUES(?,?,?,?,?,?,?)",
                (x["qid"],x["rid"],r["stem"],r["answer"],r["analysis"],x["flag"],ts))
# 修正漏置答案卷标记
con.executemany("UPDATE resources SET is_answer_key=1 WHERE id=?",[(r,) for r in vol_rids])
qa.save(con,findings,source="d518")
con.commit()
con.close()
print("已备份并出池:",len(findings),"  置答案卷标记:",len(vol_rids))
