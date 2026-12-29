# -*- coding: utf-8 -*-
import sys, sqlite3, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT d.id did, d.name dname, d.subject dsub, o.id oid, o.subject osub, d.question_count qc
                    FROM resources d JOIN resources o ON o.id=d.dup_of
                    WHERE d.dup_of IS NOT NULL AND IFNULL(d.subject,'')<>IFNULL(o.subject,'')""").fetchall()
print("副本学科与原件不一致:", len(rows), "条")
cnt = collections.Counter((r["osub"], r["dsub"]) for r in rows)
for k, v in cnt.most_common(): print("  原件", k[0], "→ 副本", k[1], ":", v, "条")
for r in rows[:15]:
    print(f"  副本[{r['did']}]标{r['dsub']} 原件[{r['oid']}]标{r['osub']} 题{r['qc']} | {r['dname'][:40]}")
print("\n副本总数:", c.execute("SELECT COUNT(*) FROM resources WHERE dup_of IS NOT NULL").fetchone()[0])
