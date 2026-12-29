# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
IDS=[18280,2237528]
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
for q in IDS:
    d=con.execute("SELECT * FROM questions WHERE id=?",(q,)).fetchone()
    print("#%d 原 qtype=%s ha=%d A=%s"%(q,d["qtype"],d["has_answer"],repr(d["answer"])))
    if ap=="--apply":
        tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
            (q,d["resource_id"],d["stem"],d["answer"],d["analysis"],"qtype_judge_fix",tn))
        con.execute("UPDATE questions SET qtype='judge', has_answer=1 WHERE id=?",(q,))
        con.execute("""UPDATE quality_flags SET active=0, detail='已纠正为judge:判断对错题,答案正确/错误有效', source='d523'
        WHERE qid=? AND flag='qtype_misjudge'""",(q,))
if ap=="--apply":
    con.commit(); print("已提交")
for q in IDS:
    d=con.execute("SELECT qtype,has_answer FROM questions WHERE id=?",(q,)).fetchone()
    print("  #%d qtype=%s ha=%d"%(q,d["qtype"],d["has_answer"]))
con.close()
