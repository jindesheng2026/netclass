# -*- coding: utf-8 -*-
"""D536 保留3条修复：剥题干括号内嵌答案字母 + 撤 watermark_banner 误报标。
用法 --dry(默认)/--apply"""
import sqlite3, re, sys, datetime
DB=r"E:\jin\netclass\data\app.db"; APPLY="--apply" in sys.argv
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
KEEP={1046696:"B",2156887:"C",2111858:None}
BR=re.compile(r"[（(]\s*([A-D])\s*[)）]")
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for qid,letter in KEEP.items():
    q=con.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    stem=q[0]
    if letter:
        m=BR.search(stem)
        if m and m.group(1)==letter:
            new=BR.sub("（）",stem)
            print("#%s 剥内嵌%s: %r -> %r"%(qid,letter,stem.strip(),new.strip()))
            if APPLY: con.execute("UPDATE questions SET stem=? WHERE id=?",(new,qid))
        else:
            print("#%s 未定位内嵌字母 %s，stem=%r"%(qid,letter,stem[:50]))
    else:
        print("#%s 题干已空括号，仅撤标"%qid)
    if APPLY:
        con.execute("UPDATE quality_flags SET active=0,detail=detail||'|D536_unflag' WHERE qid=? AND flag='watermark_banner'",(qid,))
        con.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
            (qid,con.execute("SELECT resource_id FROM questions WHERE id=?",(qid,)).fetchone()[0],"UNFLAG","d536_keep3",
             "watermark_banner误报/三要素在位/剥内嵌答案字母","qa",now))
if APPLY:
    con.commit()
    for qid in KEEP:
        f=con.execute("SELECT flag,active FROM quality_flags WHERE qid=?",(qid,)).fetchall()
        print("#%s 复核 flags:"%qid,[(x["flag"],x["active"]) for x in f])
con.close()
