# -*- coding: utf-8 -*-
r"""quality_gate.py —— 旧入口，判据与写库都已搬进 qa.py。

留这个文件只为两个原因：
  1. ingest.py 的调用点（`import quality_gate as _qg` + `_qg.apply(conn, rid)`）一个字不改；
  2. 出问题能把壳换回旧实现，回滚不用追调用链。

新代码请直接 `import qa`。这里的 `check_q` / `scan_rid` / `apply` / `report` 都是转发。

用法（照旧）：
  python quality_gate.py --rid 17501        单卷判
  python quality_gate.py --scan --lo 1 --hi 100000   存量扫描（分片）
  python quality_gate.py --report --sample 5         汇总 + 抽样
"""
import argparse
import sqlite3
import time

import qa

# 兼容旧形状：code, 中文名, 函数, 严重度
RULES = [(flag, cn, fn, sev) for _code, flag, cn, fn, sev in qa.STRUCTURAL]
SEV_NAME = {1: "block", 2: "warn"}
DB = qa.DB


def check_q(q):
    """单题判据（转 qa.check_q）。"""
    return qa.check_q(q)


def ensure_table(conn):
    return qa.ensure_table(conn)


def scan_rid(conn, rid, source="scan", write=True):
    """逐题判，返回 [(qid, rid, flag, sev, detail), ...]；write=True 时落库。"""
    findings = qa.audit(conn, rid)
    if write and findings:
        qa.save(conn, findings, source=source)
        qa.repair(conn, findings)
    return [(f["qid"], f["rid"], f["flag"], f["sev"], f["detail"]) for f in findings]


def apply(conn, rid, source="gate"):
    """入库时调用：block 级命中 → 该题 pickable=0。返回 (nblock, nwarn)"""
    hits = scan_rid(conn, rid, source=source)
    block = [h for h in hits if h[3] == 1]
    return len(block), len(hits) - len(block)


def report(conn, sample=0):
    print(qa.report(conn))
    if sample:
        ensure_table(conn)
        for (flag,) in conn.execute("SELECT DISTINCT flag FROM quality_flags WHERE active=1"):
            print("\n【%s】样例：" % flag)
            for r in conn.execute("""SELECT f.qid, f.detail FROM quality_flags f
                                     WHERE f.flag=? AND f.active=1 LIMIT ?""", (flag, sample)):
                print("  #%d %s" % (r[0], r[1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--lo", type=int, default=1)
    ap.add_argument("--hi", type=int, default=10 ** 9)
    ap.add_argument("--rid", type=int)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--sample", type=int, default=0)
    a = ap.parse_args()

    conn = sqlite3.connect(DB, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=120000")

    if a.report:
        report(conn, a.sample)
        return
    if a.rid:
        hits = scan_rid(conn, a.rid, source="manual")
        print("卷%d 命中 %d 条" % (a.rid, len(hits)))
        for h in hits[:40]:
            print("  #%d %-18s %s" % (h[0], h[2], h[4]))
        conn.commit()
        return
    if a.scan:
        t0 = time.time()
        rids = [r[0] for r in conn.execute(
            "SELECT DISTINCT resource_id FROM questions "
            "WHERE resource_id>=%d AND resource_id<=%d" % (a.lo, a.hi))]
        n = 0
        for i, rid in enumerate(rids, 1):
            n += len(scan_rid(conn, rid, source="scan"))
            if i % 500 == 0:
                conn.commit()
                print("卷 %d/%d，标记 %d 条，%.0fs" % (i, len(rids), n, time.time() - t0), flush=True)
        conn.commit()
        print("扫描完成：%d 卷，%d 条标记，%.1fs" % (len(rids), n, time.time() - t0))
        return
    print(__doc__)


if __name__ == "__main__":
    main()