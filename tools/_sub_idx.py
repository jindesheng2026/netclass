# -*- coding: utf-8 -*-
import sys, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print([r[1] for r in c.execute("PRAGMA index_list(questions)")])
def t(sql, args=()):
    t0=time.time(); n=len(c.execute(sql,args).fetchall()); return round(time.time()-t0,2), n
base = " FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.stem LIKE ? ESCAPE '\\'"
print("现状 sub:", t("SELECT q.id"+base+" AND q.sub=?", ('%摩擦力%','作图')))
print("plan:", c.execute("EXPLAIN QUERY PLAN SELECT q.id"+base+" AND q.sub=?", ('%摩擦力%','作图')).fetchall())
t0=time.time(); c.execute("CREATE INDEX IF NOT EXISTS ix_questions_sub ON questions(sub)"); c.commit()
print("建索引耗时", round(time.time()-t0,2))
print("后续 sub:", t("SELECT q.id"+base+" AND q.sub=?", ('%摩擦力%','作图')))
print("plan:", c.execute("EXPLAIN QUERY PLAN SELECT q.id"+base+" AND q.sub=?", ('%摩擦力%','作图')).fetchall())
print("全库:", t("SELECT q.id"+base, ('%摩擦力%',)))
print("kind choice:", t("SELECT q.id"+base+" AND q.qtype='choice'", ('%欧姆定律%',)))
