# -*- coding: utf-8 -*-
import sqlite3, datetime, sys
DB=r"E:\jin\netclass\data\app.db"
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
UNFLAG=[131629]
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for qid in UNFLAG:
        rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(qid,)).fetchone()[0]
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='watermark_banner'",(qid,))
        con.execute("INSERT INTO q_review_log(id,qid,rid,code,action,detail,uid,at) VALUES(NULL,?,?,?,?,?,?,?)",
        (qid,rid,"D531","UNFLAG","复核：题干/选项/答案/表格全在位，水印横幅移除后无缺失，撤销留档","qa",tn))
    con.commit()
    print("撤销留档",len(UNFLAG))
else:
    print("dry 撤销",len(UNFLAG))
con.close()
