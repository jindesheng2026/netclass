# -*- coding: utf-8 -*-
"""§165 补：A 类 6 条的 analysis 截断（解析吞下一题/吞知识点段落）"""
import sys, argparse
sys.path.insert(0, r"E:\jin\netclass")
import db

ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()

CUTS = {
    # 截到「正确理解各概念的含义．」
    1702549: "此题考查了平均数、中位数、众数和方差的意义，解题的关键是正确理解各概念的含义．",
    1703273: "此题考查了平均数、中位数、众数和方差的意义，解题的关键是正确理解各概念的含义．",
    # 截到「求线段长度是解题关键．」
    1702555: "本题为典型的将军饮马模型，熟练掌握轴对称的性质，并运用勾股定理求线段长度是解题关键．",
    1703150: "本题为典型的将军饮马模型，熟练掌握轴对称的性质，并运用勾股定理求线段长度是解题关键．",
}

with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    c.execute("create table if not exists _q187anl_bak as select * from questions where 0")
    for qid, tail in CUTS.items():
        r = c.execute("select analysis from questions where id=?", (qid,)).fetchone()
        cur = r[0] or ""
        pos = cur.find(tail)
        if pos < 0:
            print("!! %s 找不到截点" % qid); continue
        new = cur[:pos + len(tail)].strip()
        print("#%-8s %d → %d" % (qid, len(cur), len(new)))
        print("    尾: %r" % new[-60:])
        c.execute("insert into _q187anl_bak select * from questions where id=? and id not in (select id from _q187anl_bak)", (qid,))
        if a.apply:
            c.execute("update questions set analysis=? where id=?", (new, qid))
    if a.apply:
        c.commit()
        print("\nAPPLIED")
    else:
        print("\nDRY")
    print("bak:", c.execute("select count(*) from _q187anl_bak").fetchone()[0])
