# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime, re
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
# qid: (flag, detail)
JOBS={
 224570:("bare_notice","答题须知残片混入题干，无题目/答案/选项/图，不可重建"),
 224589:("stem_answer_shell","题干为答案叙述段无提问结构，答案/解析/选项空，rid目录图文双丢"),
 224598:("stem_answer_shell","题干为答案叙述段无提问结构，答案/解析/选项空，rid目录图文双丢"),
}
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for q,(flag,detail) in JOBS.items():
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    if not d: print("#%d 缺失"%q); continue
    ans=con.execute("SELECT COUNT(*) c FROM answers WHERE question_id=?",(q,)).fetchone()["c"]
    g=con.execute("SELECT COUNT(*) c FROM golden_truth WHERE qid=?",(q,)).fetchone()["c"]
    if ans or g: print("#%d 护栏不符 ans=%d golden=%d 跳过"%(q,ans,g)); continue
    print("#%d -> 出池 [%s]"%(q,flag))
    if ap=="--apply":
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (q,d["resource_id"],d["stem"],d["answer"],d["analysis"],flag+"_drop",tn))
        con.execute("UPDATE questions SET pickable=0 WHERE id=?",(q,))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=1,detail=excluded.detail,active=1""",
                    (q,d["resource_id"],flag,1,detail,tn,"d523"))
if ap=="--apply":
    con.commit(); print("已提交")
# 复核
for q in JOBS:
    p=con.execute("SELECT pickable FROM questions WHERE id=?",(q,)).fetchone()
    print("  #%d pick=%s"%(q,p["pickable"] if p else "缺失"))
con.close()
