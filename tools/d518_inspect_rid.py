# -*- coding: utf-8 -*-
import sys, os, sqlite3
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
for rid in (13761,20315,40344):
    n=con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1",(rid,)).fetchone()["c"]
    opts=con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1 AND options<>''",(rid,)).fetchone()["c"]
    imgs=con.execute("SELECT COUNT(*) c FROM questions WHERE resource_id=? AND pickable=1 AND images<>''",(rid,)).fetchone()["c"]
    print("\n=== rid=%d 在池=%d 有选项=%d 有图=%d ==="%(rid,n,opts,imgs))
    for r in con.execute("SELECT id,qtype,stem,answer,analysis,options FROM questions WHERE resource_id=? AND pickable=1 LIMIT 6",(rid,)):
        print("  #%d [%s] 答:%s 解析:%s"%(r['id'],r['qtype'],(r['answer'] or '')[:14],(r['analysis'] or '')[:14]))
        print("      干:",(r['stem'] or '')[:60].replace("\n"," "))
# 原卷是否有记录
print("\n--- resources 表样例 ---")
try:
    cols=[c[1] for c in con.execute("PRAGMA table_info(resources)")]
    print("cols:",cols)
    for r in con.execute("SELECT * FROM resources WHERE id IN (13761,20315,40344)"):
        print(dict(r))
except Exception as e:
    print("resources err",e)
con.close()
