# -*- coding: utf-8 -*-
"""重解抽样：对指定卷 parse 后打印若干题（不写库）"""
import os, sys
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, parser

rid = int(sys.argv[1])
n_head = int(sys.argv[2]) if len(sys.argv) > 2 else 4
n_tail = int(sys.argv[3]) if len(sys.argv) > 3 else 3
rec = dict(db.q1("SELECT * FROM resources WHERE id=?", (rid,)))
status, qs, msg, quality = parser.parse_resource(rec)
print("卷", rid, rec["name"][:60], "|", status, msg, "| 题", len(qs))
pick = qs[:n_head] + ([None] if n_tail and len(qs) > n_head + n_tail else []) + qs[-n_tail:]
for q in pick:
    if q is None:
        print("   ......")
        continue
    st = (q["stem"] or "").replace("\n", " ")[:110]
    an = (q["answer"] or "").replace("\n", " ")[:60]
    print("  #%s [%s] %s | 答:%s | img%d" % (q["seq"], q["qtype"], st, an or "-", len(q.get("images") or [])))
