# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
APPLY = "--apply" in sys.argv
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("select id,analysis from questions where pickable=1 and analysis like '%声明%试题解析著作权%'").fetchall()
    cut, skip = [], []
    for qid, anl in rows:
        anl = anl or ""
        pos = anl.find("声明")
        head = anl[:pos].rstrip().rstrip(u"）)．。；\n").rstrip() if pos >= 0 else ""
        if pos >= 0 and len(head) >= 20:
            cut.append((qid, anl, head))
        else:
            skip.append((qid, pos, len(head)))
    print("残 %d | 可截 %d | 跳过 %d" % (len(rows), len(cut), len(skip)))
    for x in cut[:6]:
        print("  #%s len%d→%d  head尾: %r" % (x[0], len(x[1]), len(x[2]), x[2][-45:]))
    for x in skip:
        print("  [跳过] #%s pos%d head%d" % x)
    if APPLY and cut:
        c.execute("create table if not exists _qcopy2_bak as select * from questions where 0")
        for x in cut:
            c.execute("insert into _qcopy2_bak select * from questions where id=? and id not in (select id from _qcopy2_bak)", (x[0],))
            c.execute("update questions set analysis=? where id=?", (x[2], x[0]))
        c.commit()
        print("\n[apply] 截 %d，备份 _qcopy2_bak" % len(cut))
        print("残留:", c.execute("select count(*) from questions where pickable=1 and analysis like '%声明%试题解析著作权%'").fetchone()[0])
    else:
        print("\n[dry]")
