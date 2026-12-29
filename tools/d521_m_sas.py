# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, datetime
ROOT=r"E:\jin\netclass"
DB=os.path.join(ROOT,"data","app.db"); MED=os.path.join(ROOT,"data","media")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.options,q.analysis
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='stem_answer_shell' AND q.pickable=1 ORDER BY q.id""").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】")
ASK=re.compile(u"求|问|计算|化简|选择|填空|判断|如图|已知|下列|多少|为什么|画出|比较|解方程|求证|证明|列式|看图|读表|根据材料|阅读下文|短文|对话|听录音|填序号|正确的是|错误的是|图中|表中|实验|探究|怎样|哪几|几点|求出")
def media_n(rid):
    p=os.path.join(MED,str(rid)); return len(os.listdir(p)) if os.path.isdir(p) else -1
drop,hold=[],[]
for r in rows:
    s=r["stem"] or ""; a=(r["answer"] or "").strip(); n=(r["analysis"] or "").strip()
    opts=r["options"] or "[]"; refs=IMG.findall(s); ask=bool(ASK.search(s))
    empty=(not a) and (not n) and opts in ("[]","","null")
    if empty and not ask and not refs and media_n(r["rid"])<=0:
        drop.append(r)
    else:
        hold.append(r)
print("出池候选",len(drop)," 留档",len(hold))
for x in drop: print("  D #%d rid=%s [%s] %s"%(x["id"],x["rid"],x["qtype"],(x["stem"] or "")[:45].replace("\n"," ")))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for x in drop:
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (x["id"],x["rid"],x["stem"],x["answer"],x["analysis"],"stem_answer_shell_drop",tn))
        con.execute("UPDATE questions SET pickable=0 WHERE id=?",(x["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=1,detail=excluded.detail,active=1""",
        (x["id"],x["rid"],"stem_answer_shell",1,"题干为答案叙述段无提问结构，答案/解析/选项空，rid目录图文双丢，不可重建","qa","d521-m"))
    con.commit()
    print("已出池",len(drop))
con.close()
