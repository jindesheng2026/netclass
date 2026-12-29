# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
COND = pick_rules.cond('q', 'r.subject')
print("cond 长度", len(COND))
for kw in ("考生", "解析：", "【答案】"):
    print("含 %-6s : %s" % (kw, kw in COND))
print("含 '考生%' :", "考生%" in COND)
for qid in (9567, 9568, 9608, 6288):
    row = c.execute("select q.id, q.pickable, (%s) ok, substr(q.stem,1,60) s from questions q join resources r on r.id=q.resource_id where q.id=?" % COND, (qid,)).fetchone()
    print("\n#%s pickable=%s cond=%s" % (row[0], row[1], row[2]))
    print("   ", repr(row[3]))
c.close()
