# -*- coding: utf-8 -*-
"""qa_equiv.py —— 切换前双跑：旧的两道闸 vs 新的 qa.audit，逐题比 (qid, flag, sev)。

为什么要这个：C1 只许「搬家」，不许「改判」。任何一条 flag 的增删都是判据变了，
必须在切之前看见，而不是等老师发现某道题突然没了。

用法：
  python tools\\qa_equiv.py            抽 20 卷对拍
  python tools\\qa_equiv.py --n 50     抽 50 卷
  python tools\\qa_equiv.py --rid 17501 指定卷
"""
import argparse
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import qa  # noqa: E402
import quality_gate as qg  # noqa: E402
import issue_gate as ig  # noqa: E402

DB = os.path.join(ROOT, "data", "app.db")


def old_flags(conn, rid):
    """旧路径：结构闸（不写库）+ 语义闸（写库后回滚，保证不动生产数据）。"""
    out = set()
    for qid, _rid, flag, sev, _d in qg.scan_rid(conn, rid, write=False):
        out.add((qid, flag, sev))
    conn.execute("BEGIN")
    try:
        ig.apply(conn, rid, source="equiv")
        for qid, flag, sev in conn.execute(
                "SELECT qid, flag, sev FROM quality_flags WHERE rid=? AND source='equiv'", (rid,)):
            out.add((qid, flag, sev))
    finally:
        conn.rollback()
    return out


def new_flags(conn, rid):
    return {(f["qid"], f["flag"], f["sev"]) for f in qa.audit(conn, rid)}


def sample_rids(conn, n):
    """按学科分组抽样：数理化 / 语文 / 英语 / 其它，各取若干，尽量覆盖判据差异面。"""
    groups = {"数理化": "数学|物理|化学|科学", "语文": "语文", "英语": "英语"}
    picked = []
    for label, pat in groups.items():
        rows = conn.execute("""SELECT r.id FROM resources r
                               WHERE r.subject GLOB ? AND EXISTS(
                                 SELECT 1 FROM questions q WHERE q.resource_id=r.id)
                               ORDER BY r.id DESC LIMIT ?""", ("*%s*" % pat.split("|")[0], n // 4)).fetchall()
        picked += [(label, r[0]) for r in rows]
    other = conn.execute("""SELECT id FROM resources
                            WHERE (subject IS NULL OR subject='') AND EXISTS(
                              SELECT 1 FROM questions q WHERE q.resource_id=resources.id)
                            ORDER BY id DESC LIMIT ?""", (n - len(picked),)).fetchall()
    picked += [("其它", r[0]) for r in other]
    return picked[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--rid", type=int)
    a = ap.parse_args()

    conn = sqlite3.connect(DB, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.isolation_level = None  # 手动事务，回滚才真的回滚
    conn.execute("PRAGMA busy_timeout=120000")

    targets = [("指定", a.rid)] if a.rid else sample_rids(conn, a.n)
    bad = 0
    for label, rid in targets:
        old, new = old_flags(conn, rid), new_flags(conn, rid)
        only_old, only_new = old - new, new - old
        status = "OK" if not only_old and not only_new else "DIFF"
        print("%-6s 卷%-7d %-5s 旧 %3d 条 / 新 %3d 条%s" % (
            label, rid, status, len(old), len(new),
            "" if status == "OK" else "  仅旧:%d 仅新:%d" % (len(only_old), len(only_new))))
        for tag, s in (("仅旧", only_old), ("仅新", only_new)):
            for qid, flag, sev in sorted(s)[:8]:
                print("    %s #%d %s sev=%s" % (tag, qid, flag, sev))
        bad += 1 if status == "DIFF" else 0
    print("\n对拍 %d 卷，差异 %d 卷" % (len(targets), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())