# -*- coding: utf-8 -*-
"""重试解析 failed 卷（D201）。

用法：
  python tools/_failed_retry.py --backup            备份 695 卷的题与卷行
  python tools/_failed_retry.py --limit 5           只试前 5 卷
  python tools/_failed_retry.py --all               全量重试（串行，结果写 CSV）
  python tools/_failed_retry.py --csv data\\export\\failed_retry.csv
"""
import argparse
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import db
import ingest

CSV = os.path.join(ROOT, "data", "export", "failed_retry.csv")


def failed_ids(kind=''):
    ids = [r["id"] for r in db.qall(
        "SELECT id FROM resources WHERE parse_status='failed' ORDER BY id")]
    if not kind:
        return ids
    import csv
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "export", "failed_scan.csv"),
                                    encoding="utf-8-sig")))
    want = set(int(x["rid"]) for x in rows if x["kind"] == kind)
    return [i for i in ids if i in want]


def backup():
    rows = []
    for rid in failed_ids():
        r = dict(db.q1("SELECT * FROM resources WHERE id=?", (rid,)))
        qs = [dict(x) for x in db.qall("SELECT * FROM questions WHERE resource_id=?", (rid,))]
        rows.append({"resource": r, "questions": qs})
    path = os.path.join(ROOT, "data", "backup", "failed_卷备份_%s.json"
                        % time.strftime("%Y%m%d_%H%M%S"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("备份 %d 卷 -> %s" % (len(rows), path))
    return path


def run(ids, csv_path=CSV, tag="retry"):
    t_all = time.time()
    out = []
    n_fix = n_fail = n_other = 0
    for i, rid in enumerate(ids, 1):
        r0 = db.q1("SELECT parse_status, question_count, name FROM resources WHERE id=?", (rid,))
        b = (r0["question_count"] or 0, r0["parse_status"])
        t = time.time()
        try:
            res = ingest.parse_one(rid, force=True)
        except Exception as e:  # parse_one 自己会兜，这里再兜一层
            res = {"ok": False, "msg": "脚本异常 %s" % e}
        dt = round(time.time() - t, 1)
        r1 = db.q1("SELECT parse_status, question_count, answer_count, parse_msg FROM resources WHERE id=?", (rid,))
        a = (r1["question_count"] or 0, r1["parse_status"])
        if a[1] == "parsed" and a[0] >= 3:
            n_fix += 1
            verdict = "修好"
        elif a[1] == "failed":
            n_fail += 1
            verdict = "仍失败"
        else:
            n_other += 1
            verdict = a[1]
        out.append({"rid": rid, "name": (r0["name"] or "")[:40], "before_n": b[0], "after_n": a[0],
                    "after_status": a[1], "verdict": verdict, "sec": dt,
                    "msg": (r1["parse_msg"] or "")[:120]})
        print("[%d/%d] %d %-40s %s题 -> %s题 %-8s %-6s %ss" % (
            i, len(ids), rid, (r0["name"] or "")[:36], b[0], a[0], a[1], verdict, dt), flush=True)
    if csv_path:
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        with open(csv_path, "w", encoding="utf-8-sig") as f:
            f.write("rid,名称,原题数,新题数,新状态,结论,耗时秒,消息\n")
            for x in out:
                f.write("%s,%s,%s,%s,%s,%s,%s,%s\n" % (
                    x["rid"], x["name"].replace(",", "，"), x["before_n"], x["after_n"],
                    x["after_status"], x["verdict"], x["sec"], x["msg"].replace(",", "，")))
    dt = time.time() - t_all
    print("\n完成 %d 卷，用 %.0f 秒：修好 %d / 仍失败 %d / 其他 %d" % (len(ids), dt, n_fix, n_fail, n_other))
    print("明细: %s" % csv_path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--backup", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--csv", default=CSV)
    ap.add_argument("--kind", default="", help="只跑 failed_scan.csv 里某一分型")
    a = ap.parse_args()
    if a.backup:
        backup()
    ids = failed_ids(a.kind)
    if a.limit:
        ids = ids[:a.limit]
    if not a.all and not a.limit and not a.kind:
        print("failed 卷 %d 个；用 --limit N 试跑或 --all 全量" % len(ids))
        sys.exit(0)
    run(ids, a.csv)
