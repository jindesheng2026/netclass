# -*- coding: utf-8 -*-
import sqlite3, os, re, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer,q.analysis,q.options
FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
IMGDEP=re.compile(u"如图|图中|下图|上图|右图|左图|图\d|见图|下表|上表|图所示|示意图|装置图|平面示意|斜线|阶梯分界线|观察图|根据图")
strip=[]
for r in rows:
    allf=(r["stem"] or "")+(r["answer"] or "")+(r["analysis"] or "")+(r["options"] or "")
    refs=IMG.findall(allf); dep=bool(IMGDEP.search(r["stem"] or ""))
    if refs or dep: continue
    if (r["answer"] or "").strip(): strip.append(r)
print("摘标",len(strip))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r in strip:
        con.execute("""UPDATE quality_flags SET active=0, detail='误标:题干文字自足,答案/解析在位,不依赖图', source='d523'
        WHERE qid=? AND flag='watermark_banner'""",(r["id"],))
    con.commit(); print("已提交")
left=con.execute("""SELECT COUNT(*) c FROM quality_flags f JOIN questions q ON q.id=f.qid
WHERE f.flag='watermark_banner' AND f.active=1 AND q.pickable=1""").fetchone()["c"]
print("剩余在池 watermark_banner",left)
con.close()
