# -*- coding: utf-8 -*-
"""731663 三处 FFFD 定点修（sort=True 实测无效：缺的是字形，不是行序）"""
import sys, re
sys.path.insert(0, r"E:\jin\netclass")
import db

APPLY = "--apply" in sys.argv
FIX = {
    2173570: lambda a: re.sub(r"x\s*(\d+)\s*\+\s*x\s*−\s*(\d+)\s*2\s*=\s*1",
                             r"x/\1+(x−\2)/2=1", a.replace("\ufffd", "x")),
    2259623: lambda a: a.replace("\ufffd=2", "x=2").replace("\ufffd=−1", "y=−1"),
    1849689: lambda a: re.sub(r"\ufffd\s*84748016", "n/84748016", a),
}
rows = db.qall("select id,seq,analysis from questions where resource_id=731663 and analysis like ?", ("%\ufffd%",))
print("命中", len(rows))
new = {}
for r in rows:
    fn = FIX.get(r["id"])
    n = fn(r["analysis"]) if fn else r["analysis"]
    new[r["id"]] = n
    print("\n#%s seq%s" % (r["id"], r["seq"]))
    print("  修前:", r["analysis"][:150].replace("\n", " "))
    print("  修后:", n[:150].replace("\n", " "))
    print("  残留 FFFD:", "\ufffd" in n)

if APPLY:
    with db.db() as conn:
        conn.execute("PRAGMA busy_timeout=900000")
        conn.execute("drop table if exists _q731663_fffd_bak")
        conn.execute("create table _q731663_fffd_bak as select id,analysis from questions where resource_id=731663 and analysis like ?", ("%\ufffd%",))
        for qid, a in new.items():
            conn.execute("UPDATE questions SET analysis=? WHERE id=?", (a, qid))
        conn.commit()
        left = conn.execute("select count(*) from questions where resource_id=731663 and analysis like ?", ("%\ufffd%",)).fetchone()[0]
        print("\n已修，全卷残留 FFFD %d 题；备份 _q731663_fffd_bak" % left)
else:
    print("\ndry（加 --apply 执行）")
