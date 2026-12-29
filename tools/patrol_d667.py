#!/usr/bin/env python3
"""D667 巡检：跑 R18–R21（gate=0 只 warn，不出池），落 quality_flags 与注册表计数。

用法：
  python tools\\patrol_d667.py --dry           只统计不写库
  python tools\\patrol_d667.py --apply         落库（sev=2，不碰 pickable）
  python tools\\patrol_d667.py --apply --rules R18,R19   只跑指定规则
"""
import argparse
import datetime
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import qa  # noqa: E402

DB = os.path.join(ROOT, "data", "app.db")
SOURCE = "D667-PATROL"
RULES = {
    "R18": (qa.r18_formula_blank, "formula_blank", 2, "数学|物理|化学|科学"),
    "R19": (qa.r19_table_flat, "table_flat", 2, "数学|物理|化学|科学"),
    "R20": (qa.r20_ad_img_ref, "ad_img_ref", 2, None),
    "R21": (qa.r21_img_squeeze, "img_squeeze", 2, None),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--rules", default="R18,R19,R20,R21")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    codes = [x.strip() for x in a.rules.split(",") if x.strip() in RULES]
    if not codes:
        raise SystemExit("没有可用规则")
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=180000")
    qa.seed(conn)
    subj = {r[0]: (r[1] or "") for r in conn.execute("SELECT id, subject FROM resources")}
    sql = ("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,points,"
           "has_answer,pickable,images FROM questions WHERE pickable=1")
    if a.limit:
        sql += " LIMIT %d" % a.limit
    counts = {c: 0 for c in codes}
    sample = {c: [] for c in codes}
    findings = []
    t0 = datetime.datetime.now()
    n = 0
    for row in conn.execute(sql):
        n += 1
        q = dict(row)
        s = subj.get(q["resource_id"], "")
        for code in codes:
            fn, flag, sev, scope = RULES[code]
            if scope and not re.search(scope, s):
                continue
            d = fn(q, {})
            if not d:
                continue
            counts[code] += 1
            if len(sample[code]) < 5:
                sample[code].append((q["id"], d[:120]))
            if a.apply and not a.dry:
                findings.append({"qid": q["id"], "rid": q["resource_id"],
                                 "flag": flag, "sev": sev, "detail": d, "patch": None})
        if n % 50000 == 0:
            print("已扫 %d 题，%s，%.0fs" % (n, counts, (datetime.datetime.now() - t0).total_seconds()), flush=True)
    print("扫描在池 %d 题，耗时 %.0fs" % (n, (datetime.datetime.now() - t0).total_seconds()))
    for code in codes:
        print(" %s %-14s %d 条  样例 %s" % (code, RULES[code][1], counts[code], sample[code][:3]))
    if findings:
        w = qa.save(conn, findings, source=SOURCE)
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        for code in codes:
            flag = RULES[code][1]
            conn.execute("""UPDATE issue_registry SET last_count=?, last_scan_at=?, last_pool=?
                            WHERE code=?""", (counts[code], now, counts[code], code))
        conn.commit()
        print("写入 quality_flags %d 条（source=%s，sev=2 只 warn，未改 pickable）" % (w, SOURCE))
    conn.close()


if __name__ == "__main__":
    main()
