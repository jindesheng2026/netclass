"""双跑：对比「弱口径」与「中口径」在 114 万题上的差异。

弱口径 = 现状 dedupe 的做法：剥图片标记 + 去空白
中口径 = normalize.stem_key：剥标记 + 去空白 + 去标点

只读，不写库。产物：
  docs/指纹口径差异-YYYYMMDD.md   摘要 + 样例
  data/fingerprint_diff_YYYYMMDD.csv  差异明细（最多 2 万行）

用法：python tools/fingerprint_diff.py
"""
import collections
import csv
import datetime
import os
import re
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import normalize  # noqa: E402

DB = os.path.join(ROOT, "data", "app.db")
TODAY = datetime.date.today().strftime("%Y%m%d")

_OLD_IMG = re.compile(r"【(?:IMG|FIG):[^】]*】")
_OLD_WS = re.compile(r"[\s\u3000\xa0]+")


def weak(stem):
    return _OLD_WS.sub("", _OLD_IMG.sub("", stem or ""))


def main():
    only = os.environ.get("DIFF_LIMIT")
    limit = int(only) if only else None
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    cur = con.cursor()
    cur.execute("select count(*) from questions")
    total = cur.fetchone()[0]
    if limit:
        total = min(total, limit)
    print("questions: %d（本次扫描 %d）" % (cur.execute("select count(*) from questions").fetchone()[0], total))

    cur.execute("select id, stem from questions order by id")
    diff = 0
    diff_fp = 0
    fig_total = 0
    fig_diff = 0
    scanned = 0
    samples = []
    t0 = time.time()
    while True:
        rows = cur.fetchmany(2000)
        if not rows:
            break
        for qid, stem in rows:
            scanned += 1
            a = weak(stem)
            b = normalize.stem_key(stem)
            has_fig = "【FIG:" in (stem or "")
            if has_fig:
                fig_total += 1
            if a != b:
                diff += 1
                if has_fig:
                    fig_diff += 1
                if len(samples) < 20000:
                    samples.append((qid, has_fig, a[:80], b[:80]))
            if a[: normalize.FINGERPRINT_LEN] != b[: normalize.FINGERPRINT_LEN]:
                diff_fp += 1
        if scanned % 200000 < 2000:
            print("  %d / %d  (%.1fs)" % (scanned, total, time.time() - t0))
        if limit and scanned >= limit:
            break
        if scanned >= total:
            break

    con.close()
    print("扫描 %d 题，全文口径不同 %d，前14字不同 %d，FIG 题 %d（其中受影响 %d）"
          % (scanned, diff, diff_fp, fig_total, fig_diff))

    csv_path = os.path.join(ROOT, "data", "fingerprint_diff_%s.csv" % TODAY)
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["qid", "has_fig", "弱口径key", "中口径key"])
        for s in samples:
            w.writerow(s)

    md_path = os.path.join(ROOT, "docs", "指纹口径差异-%s.md" % TODAY)
    pct = (100.0 * diff / scanned) if scanned else 0
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write("# 指纹口径差异 %s\n\n" % TODAY)
        fh.write("弱口径（现状 dedupe：剥标记+去空白） vs 中口径（stem_key：剥标记+去空白+去标点）\n\n")
        fh.write("| 指标 | 数值 |\n|---|---|\n")
        fh.write("| 扫描题数 | %d |\n" % scanned)
        fh.write("| 全文 key 不同 | %d（%.2f%%） |\n" % (diff, pct))
        fh.write("| 前 %d 字不同（影响配对） | %d |\n" % (normalize.FINGERPRINT_LEN, diff_fp))
        fh.write("| 含 FIG 标记的题 | %d |\n" % fig_total)
        fh.write("| 其中受影响 | %d |\n" % fig_diff)
        fh.write("\n明细：`data/fingerprint_diff_%s.csv`（最多 2 万行）\n" % TODAY)
        if samples:
            fh.write("\n## 前 30 条样例\n\n")
            fh.write("| qid | FIG | 弱口径 | 中口径 |\n|---|---|---|---|\n")
            for qid, fig, a, b in samples[:30]:
                fh.write("| %s | %s | %s | %s |\n" % (qid, "是" if fig else "", a.replace("|", "/"), b.replace("|", "/")))
    print("写入：", md_path)
    print("写入：", csv_path)


if __name__ == "__main__":
    main()