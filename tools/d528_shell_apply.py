# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, datetime, sys
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=[dict(r) for r in con.execute(
  "SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer,q.has_answer,q.analysis FROM questions q "
  "WHERE q.pickable=1 AND q.id IN (SELECT qid FROM quality_flags WHERE flag='answer_lead_shell' AND active=1) ORDER BY q.id")]
IMG=re.compile(r"【IMG:([^】]*)】"); TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
def nz(s): return re.sub(r"\s","",TAG.sub("",IMG.sub("",s or "")))
LEAD=re.compile(r"^(解|解答|答|证明|分析|解析|思路|点拨|略|暂无|无)[:：]?[．。，,；;、\s]*")
flip=[]
for r in rows:
    core=nz(r["answer"]); m=LEAD.match(core); rest=LEAD.sub("",core) if m else core
    val=re.sub(r"[。．，,；;：:、（）()【】√×对错是_＿？?．.·\-−+=/]","",rest)
    han=len(re.findall(r"[一-龥]",rest))
    if m and not(val or re.search(r"[0-9]",core) or re.search(r"[A-Za-z]",core) or re.search(r"[①-⑳⒈-⒛]",core)) and han<=2:
        flip.append(r)
print("剥壳翻0=%d"%len(flip))
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r in flip:
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["rid"],r["stem"],r["answer"],r["analysis"],"answer_lead_shell_strip",tn))
        con.execute("UPDATE questions SET answer='', has_answer=0 WHERE id=?",(r["id"],))
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='answer_lead_shell'",(r["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
        VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=2,detail=excluded.detail,active=1""",
        (r["id"],r["rid"],"answer_lead_shell",2,"答案仅引导词壳（解:/答:），已剥空；解析空、答案主体待回源补","qa","d528"))
        con.execute("""INSERT INTO q_review_log(id,qid,rid,code,action,detail,uid,at)
        VALUES(NULL,?,?,?,?,?,?,?)""",
        (r["id"],r["rid"],"D528","STRIP","壳剥空 ha1→0，待回源补答案解析","qa",tn))
    con.commit()
    print("已剥空+ha=0",len(flip))
con.close()
