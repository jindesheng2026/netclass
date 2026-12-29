# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, re
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for flag in ("watermark_banner","tail_relic_clean"):
    rows=con.execute("SELECT f.qid,f.detail,q.stem,q.analysis,q.images,q.pickable FROM quality_flags f LEFT JOIN questions q ON q.id=f.qid WHERE f.flag=? AND f.active=1 AND q.pickable=1",(flag,)).fetchall()
    grp=collections.Counter((r["detail"] or "").split(";")[0] for r in rows)
    print("\n===== %s 在池 %d ====="%(flag,len(rows)))
    for k,c in grp.items(): print("  %-28s %d"%(k,c))
    # 残文关键词复核：题干尾部是否还残留卷头/装订线/横幅词
    relic=re.compile(r'学校|班级|学号|姓名|考号|考场|座位号|密封|装订线|答题卡|题号|一、|二、|三、|四、|听一遍|涂黑|涂改|满分|分钟|测试姓名')
    n_relic=0
    for r in rows:
        tail=(r["stem"] or "")[-60:]
        if relic.search(tail): n_relic+=1
    print("  尾部仍含残文词:",n_relic)
con.close()
