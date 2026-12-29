# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in [1702549, 1702555, 1703150, 1703155, 1703273, 1703315]:
        r = c.execute("select id, answer, analysis from questions where id=?", (qid,)).fetchone()
        t = tuple(r)
        a = t[2] or ""
        print("=" * 72)
        print("#%s  ans=%r  anl_len=%d" % (t[0], t[1], len(a)))
        # 找吞题痕迹
        sus = []
        for pat in [r"\n\d{3}[．.]", "【要点诠释】", "典例", "1．旋转", "2．平移"]:
            for m in re.finditer(pat, a):
                sus.append((m.start(), pat))
        print("  吞痕:", sus[:8])
        print("  尾 200:", repr(a[-200:]))
