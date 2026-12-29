# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    r = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.has_answer,q.pickable,r.name,r.ext,r.path from questions q join resources r on r.id=q.resource_id where q.id=1872964").fetchone()
    if not r:
        print("不存在"); raise SystemExit
    t = tuple(r)
print("#%s | rid=%s seq=%s | qtype=%s" % (t[0], t[1], t[2], t[3]))
print("卷:", t[11])
print("文件:", t[13])
print("pickable=%s has_answer=%s images=%s" % (t[10], t[9], t[8]))
print("\n=== STEM (%d) ===" % len(t[4] or ""))
print(t[4] or "")
print("\n=== OPTIONS ===")
print(t[5] or "")
print("\n=== ANSWER (%d) ===" % len(t[6] or ""))
print(t[6] or "")
print("\n=== ANALYSIS (%d) ===" % len(t[7] or ""))
print(t[7] or "")
