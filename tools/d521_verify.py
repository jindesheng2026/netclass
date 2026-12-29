# -*- coding: utf-8 -*-
import sqlite3, os, sys
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
bak=con.execute("SELECT COUNT(*) n FROM _d518_bak WHERE flag='d521_ha_restore'").fetchone()["n"]
ha=con.execute("SELECT COUNT(*) n FROM questions WHERE has_answer=1 AND qtype='choice' AND id IN (SELECT id FROM _d518_bak WHERE flag='d521_ha_restore')").fetchone()["n"]
print("备份",bak,"已翻ha=1",ha)
for r in con.execute("SELECT id,answer,has_answer FROM questions WHERE id IN (SELECT id FROM _d518_bak WHERE flag='d521_ha_restore' LIMIT 5)"):
    print("  #%d ha=%s 答:%s"%(r["id"],r["has_answer"],r["answer"]))
con.close()
