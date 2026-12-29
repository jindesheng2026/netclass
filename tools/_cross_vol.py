# -*- coding: utf-8 -*-
"""整卷核对：打印某卷全部题的 seq / 解析开头题号 / 题干前 34 / 解析前 54"""
import os, re, sys, sqlite3
os.chdir(r"E:\jin\netclass")
ANN = re.compile(r"^\s*(?:【(?:答案|解析|详解)】\s*)?(?:第\s*(\d{1,2})\s*题|(\d{1,2})\s*[．.、](?!\d))")

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for rid in [int(x) for x in sys.argv[1:]] or [5678, 143536, 23379]:
    r = c.execute("SELECT id, name, path FROM resources WHERE id=?", (rid,)).fetchone()
    print("=" * 78)
    print("卷%s %s" % (rid, (r["name"] if r else "?")[:60]))
    if r:
        print("路径:", (r["path"] or "")[:96])
    for q in c.execute("SELECT seq, stem, analysis FROM questions WHERE resource_id=? ORDER BY seq", (rid,)):
        an = (q["analysis"] or "").lstrip()
        m = ANN.match(an)
        n = (m.group(1) or m.group(2)) if m else ""
        flag = "  " if (not n or str(n) == str(q["seq"])) else "XX"
        print("%s seq=%-3s 解析头=%-4s 题干:%s" % (flag, q["seq"], n or "-", (q["stem"] or "")[:34].replace("\n", " ")))
        print("            解析:%s" % an[:54].replace("\n", " "))
