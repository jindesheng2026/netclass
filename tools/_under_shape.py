# -*- coding: utf-8 -*-
"""看指定卷正文结构：总行数、答案段起始位置、题号行分布"""
import os, sys, re
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, textkit

QNUM = re.compile(r"^\s*(\d{1,3})\s*[．.、]")
ANS = ("参考答案", "答案", "【解析】", "解析", "评分标准")
for rid in sys.argv[1:]:
    rid = int(rid)
    r = dict(db.q1("SELECT path,name,ext FROM resources WHERE id=?", (rid,)))
    lines = [x if isinstance(x, str) else "".join(map(str, x)) for x in textkit.extract_text_lines(r["path"], r["ext"])]
    lines = [l.strip() for l in lines if l.strip()]
    n = len(lines)
    print("\n=== 卷 %d %s | 行 %d" % (rid, (r["name"] or "")[:50], n))
    hits = [(i, l) for i, l in enumerate(lines) if any(k in l for k in ANS)]
    print("  答案类行:", len(hits), "首现于", (hits[0][0] if hits else -1), "/", n)
    qpos = [i for i, l in enumerate(lines) if QNUM.match(l)]
    print("  题号行:", len(qpos), "位置区间", (qpos[0], qpos[-1]) if qpos else None)
    for i in range(min(n, 6)):
        print("   %3d %s" % (i, lines[i][:90]))
    for i, l in hits[:3]:
        print("   A%3d %s" % (i, l[:90]))
