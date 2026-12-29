# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rows = c.execute("""select id, resource_id, length(stem), substr(replace(stem,char(10),' / '),1,50)
        from questions where stem like '%要点诠释%'""").fetchall()
    print("含要点诠释 总数:", len(rows))
    pk = sum(1 for r in rows if True)
    r2 = c.execute("select count(*) from questions where stem like '%要点诠释%' and pickable=1").fetchone()[0]
    print("其中池内:", r2)
    # 反例研究：这些题里有没有真题目形态（含问号或空位 or 选项>=2）
    print("\n=== 有选项或含问号/空位的（疑似真题）===")
    susp = 0
    for r in rows:
        t = tuple(r)
        q = c.execute("select options, stem from questions where id=?", (t[0],)).fetchone()
        opts = q[0] or "[]"
        stem = q[1] or ""
        has_opt = opts not in ("[]", "", None)
        has_q = ("？" in stem) or ("?" in stem) or ("____" in stem) or ("（ ）" in stem) or ("（　" in stem)
        if has_opt or has_q:
            susp += 1
            print("#%-8s opt=%-4s qmark=%s | %s" % (t[0], "Y" if has_opt else "N", "Y" if has_q else "N", t[3]))
    print("\n疑似真题合计:", susp)
