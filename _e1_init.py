import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, engines
db.init_db()
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000")
    cols=[r[1] for r in conn.execute("PRAGMA table_info(resources)").fetchall()]
    print("parser_ver 在列中:", "parser_ver" in cols)
    print("已有非空 parser_ver 卷数:", conn.execute("select count(*) from resources where parser_ver is not null").fetchone()[0])
print("当前引擎指纹:", engines.fingerprint())
for fn,h in engines.detail(): print("  %-18s %s"%(fn,h))
