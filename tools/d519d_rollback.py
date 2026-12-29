# -*- coding: utf-8 -*-
# D519-D 回滚 8 条整体知识点标签题（剥离后残词），恢复备份旧答案，清 answer_tag_trim
import sqlite3, os, sys, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
ROLL=[1851717,2091051,2125094,2184688,2185406,2185540,2230918,2231012]
con=sqlite3.connect(DB,timeout=120); con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
n=0
for tid in ROLL:
    b=con.execute("SELECT answer FROM _d518_bak WHERE id=? ORDER BY ts DESC LIMIT 1",(tid,)).fetchone()
    if not b:
        print("!! 无备份",tid); continue
    con.execute("UPDATE questions SET answer=? WHERE id=?",(b["answer"],tid))
    con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='answer_tag_trim'",(tid,))
    n+=1
    print("回滚 #%d 答:[%s]"%(tid,b["answer"][:30]))
con.commit(); con.close()
print("已回滚:",n)
