# -*- coding: utf-8 -*-
import sqlite3, os, csv, datetime, sys
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
CLEAN=[450979,748240,751772,1568425,2115745]
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=[dict(r) for r in con.execute("SELECT id,resource_id rid,qtype,stem,answer,analysis FROM questions WHERE id IN (%s)"%",".join("?"*len(CLEAN)),CLEAN)]
print("剥净解析=%d"%len(rows))
for r in rows:
    print("  #%s [%s] ans=%s an=%s"%(r["id"],r["qtype"],(r["answer"] or "")[:24],(r["analysis"] or "")[:24]))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r in rows:
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["rid"],r["stem"],r["answer"],r["analysis"],"analysis_shell_strip",tn))
        con.execute("UPDATE questions SET analysis='' WHERE id=?",(r["id"],))
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='analysis_shell'",(r["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=2,detail=excluded.detail,active=1""",
        (r["id"],r["rid"],"analysis_shell",2,"解析为残壳/姓名卷名混入/炸行碎片，已剥空；答案保留，解析待回源补","qa","d529"))
        con.execute("INSERT INTO q_review_log(id,qid,rid,code,action,detail,uid,at) VALUES(NULL,?,?,?,?,?,?,?)",
        (r["id"],r["rid"],"D529","STRIP_AN","解析壳剥空，答案保留待回源补解析","qa",tn))
    con.commit()
    print("已剥空解析",len(rows))
con.close()
