# -*- coding: utf-8 -*-
"""D537 R15 三条 choice 答案 'D。'/'B。' 剥尾部句号归一为单字母。--dry/--apply"""
import sqlite3, re, sys, datetime
DB=r"E:\jin\netclass\data\app.db"; APPLY="--apply" in sys.argv
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB, uri=not APPLY, timeout=120)
con.row_factory=sqlite3.Row
TARGET={1620912,1658840,1797500}
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for qid in TARGET:
    r=con.execute("SELECT id,resource_id,answer FROM questions WHERE id=?",(qid,)).fetchone()
    a=(r["answer"] or "").strip()
    m=re.fullmatch(r"([A-D])[。．.、]?",a)
    if m:
        print("#%s %r -> %s"%(qid,a,m.group(1)))
        if APPLY:
            con.execute("UPDATE questions SET answer=? WHERE id=?",(m.group(1),qid))
            con.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                (qid,r["resource_id"],"R15","trim","choice答案剥尾部句号归一","qa",now))
    else:
        print("#%s 未匹配单字母: %r"%(qid,a))
if APPLY:
    con.commit()
    for qid in TARGET:
        print("复核",qid,con.execute("SELECT answer FROM questions WHERE id=?",(qid,)).fetchone()["answer"])
con.close()
