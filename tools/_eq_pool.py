import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
where = " AND ".join(["(%s)" % pick_rules.cond("q", "r.subject")] + ["(%s)" % w for w in pick_rules.QUERY_WHERE])
for qid in (1152301,):
    sql = "SELECT 1 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.id=? AND " + where
    print("qid", qid, "满足组卷条件:", c.execute(sql, (qid,)).fetchone() is not None)
