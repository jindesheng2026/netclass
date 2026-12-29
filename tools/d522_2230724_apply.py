# -*- coding: utf-8 -*-
import sqlite3, os, re, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
r=con.execute("SELECT id,resource_id,answer FROM questions WHERE id=2230724").fetchone()
old=r["answer"]
# 剥前导半角【答案】标签，剥尾部【知识点】…行
b=re.sub(r"^\s*【?\s*答案\s*】\s*","",old)
b=re.split(r"【\s*知识点\s*】",b)[0].strip()
print("旧:",repr(old)," 新:",repr(b))
assert re.fullmatch(r"[0-9A-Za-z°．.或\s\-−+/]*",b) and len(b)>=1
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
            (r["id"],r["resource_id"],None,old,None,"answer_tag_trim",ts))
con.execute("UPDATE questions SET answer=? WHERE id=?",(b,r["id"]))
con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='answer_relic_roll'",(r["id"],))
con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,active=1""",
(r["id"],r["resource_id"],"answer_tag_trim",0,"答案前导半角标签与尾部知识点行截断，短答案 4 保留","qa","d522"))
con.commit()
print("已写库",b)
con.close()
