# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.options
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='opt_resid' AND q.pickable=1 ORDER BY q.id""").fetchall()
# 章节号起截断：4.3 / 6.2 型；或 【IMG…】 后接 课堂练习/章节标题
SEC=re.compile(u"\s*\d+\.\d+\s*[^\s].*$")
for r in rows:
    opts=json.loads(r["options"] or "[]")
    print("#%d 原选项数 %d"%(r["id"],len(opts)))
    new=[]
    for i,o in enumerate(opts):
        m=SEC.search(o)
        if m and i==len(opts)-1:
            print("  D 剥尾: %s"%repr(o))
            o2=o[:m.start()].rstrip()
            print("  D 新  : %s"%repr(o2))
            new.append(o2)
        else:
            new.append(o)
con.close()
