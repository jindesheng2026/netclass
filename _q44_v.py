# -*- coding: utf-8 -*-
"""落库后验证：对比 bak 与现表"""
import sys, os, json
sys.path.insert(0, r"E:\jin\netclass")
import db

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    n = c.execute("select count(*) from _q44_bak").fetchone()[0]
    print("备份 _q44_bak:", n)
    for qid in [2143492, 2133111, 2256721]:
        b = c.execute("select options, images from _q44_bak where id=?", (qid,)).fetchone()
        a = c.execute("select options, images from questions where id=?", (qid,)).fetchone()
        print("=" * 60)
        print("#%s" % qid)
        print("  before opts:", (b[0] if b else None), "| images:", (b[1] if b else None))
        print("  after  opts:", (a[0] if a else None), "| images:", (a[1] if a else None))
    # 全库：选项图堆题干（4图 + options 空）还剩多少
    left = c.execute("""
        select count(*) from questions
        where pickable=1 and options in ('[]','') and stem like '%【IMG:%'
    """).fetchone()[0]
    print("\npickable 且 options 空但有 IMG:", left)
