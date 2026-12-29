# -*- coding: utf-8 -*-
"""D420-3 解析字段(analysis)水印清理，口径同题干；options 与会破坏选项位次，只报不改"""
import sqlite3, re, sys, json, time
sys.path.insert(0, r"E:\jin\netclass")
import _e24_headfoot as H

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
U = re.compile(r"(?:ht+ps?://|www\.)[A-Za-z0-9./\-_~:?=&%#]*|[\u4e00-\u9fa5]{0,8}(?:教育网|资源网|学科网|菁优网)|2-1-c-n-j-y", re.I)


def main():
    apply = "--apply" in sys.argv
    con = sqlite3.connect(DB)
    con.execute("PRAGMA busy_timeout=900000")
    rows = con.execute("select id,analysis from questions where analysis like '%http%' or analysis like '%www.%' or analysis like '%教育网%' or analysis like '%资源网%' or analysis like '%c-n-j-y%'").fetchall()
    hits = []
    for qid, a in rows:
        if not U.search(a or ""):
            continue
        new = []
        for ln in a.split("\n"):
            r, ch = H.clean_line(ln)
            if r is None:
                continue
            new.append(r)
        ns = re.sub(r"[ \t]+\n", "\n", "\n".join(new)).strip()
        if ns != a:
            hits.append((qid, a, ns))
    print("analysis 命中", len(rows), " 实际改动", len(hits))
    for qid, o, n in hits[:6]:
        print("----", qid)
        print("  BEFORE", repr(o[-100:]))
        print("  AFTER ", repr(n[-100:]))
    print("处理后仍含", len([1 for q, o, n in hits if U.search(n)]))
    json.dump([{"id": q, "old": o, "new": n} for q, o, n in hits],
              open(EXP + r"\解析字段水印台账_%s.json" % time.strftime("%Y%m%d_%H%M"), "w", encoding="utf-8"), ensure_ascii=False)
    if apply and hits:
        have = con.execute("select name from sqlite_master where type='table' and name='_d420_ana_bak'").fetchone()
        if not have:
            con.execute("create table _d420_ana_bak as select id, analysis from questions where 0")
        con.executemany("insert into _d420_ana_bak values (?,?)", [(q, o) for q, o, n in hits])
        con.executemany("update questions set analysis=? where id=?", [(n, q) for q, o, n in hits])
        con.commit()
        print("已写库", len(hits))


if __name__ == "__main__":
    main()
