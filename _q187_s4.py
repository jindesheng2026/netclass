# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db, re
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("""select id, resource_id, qtype, stem, answer, analysis
        from questions where pickable=1 and answer like '%(1)%' and (answer like '%(2)%' or answer like '%(3)%')
        limit 60000""").fetchall()
print("answer含(1)(2) :", len(rows))
hit = []
for r in rows:
    t = tuple(r)
    stem = t[3] or ""
    if "（1）" in stem or "(1)" in stem:
        continue
    hit.append(t)
print("stem 内无 (1) 的:", len(hit))
for t in hit[:20]:
    print("#%-8s %-6s | stem=%r" % (t[0], t[2], (t[3] or "")[:70].replace("\n", " / ")))
    print("        ans=%r" % (t[4] or "")[:50].replace("\n", " / "))
