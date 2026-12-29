# -*- coding: utf-8 -*-
"""D437 peek: 看 #1736492 的字段与图"""
import sqlite3
import re
import os
import sys
from PIL import Image

DB = r"E:\jin\netclass\data\app.db"
MED = r"E:\jin\netclass\data\media"

con = sqlite3.connect(DB, timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
q = cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.analysis,
                          q.answer,q.has_answer,q.images,q.pickable,q.score,q.points
                   FROM questions q WHERE q.id=1736492""").fetchone()
if not q:
    print("NOT FOUND")
    sys.exit()
for k in q.keys():
    v = q[k]
    s = "" if v is None else str(v)
    print("== %s ==" % k)
    print(s[:3000])
    print()

r = cur.execute("SELECT id,name,path,subject,grade,stage FROM resources WHERE id=?", (q["resource_id"],)).fetchone()
print("== 卷 ==", dict(r) if r else None)

refs = re.findall(r"【IMG:([^】]+)】", " ".join(str(q[k] or "") for k in ("stem", "options", "analysis")))
print("\n引用 %d 个：" % len(refs))
for ref in refs:
    cand = [os.path.join(MED, str(q["resource_id"]), ref), os.path.join(MED, ref)]
    f = next((c for c in cand if os.path.exists(c)), None)
    if f:
        try:
            im = Image.open(f)
            print("  %-30s %sx%s  %d KB  %s" % (ref, im.width, im.height, os.path.getsize(f) // 1024, f))
        except Exception as e:
            print("  %s ERR %s" % (ref, e))
    else:
        print("  %-30s MISSING" % ref)
con.close()
