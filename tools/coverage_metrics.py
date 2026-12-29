#!/usr/bin/env python3
"""学科 × 学段覆盖度指标（P2-3），落盘 data/覆盖度指标.html 与 .json。

口径：在池题（pickable=1）按 resources.subject × resources.grade 汇总；
目标矩阵覆盖小学一至六年级、初中七至九年级、高中高一至高三；
缺口阈值默认 2000 题/格（可按 --min 调），未标注资源单列审计。

用法：
  python tools\\coverage_metrics.py            预览
  python tools\\coverage_metrics.py --apply    落盘报告
"""
import argparse
import datetime
import html
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402

DB = config.DB_PATH
OUT_HTML = os.path.join(ROOT, "data", "覆盖度指标.html")
OUT_JSON = os.path.join(ROOT, "data", "覆盖度指标.json")
GRADES = ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级",
          "七年级", "八年级", "九年级", "高一", "高二", "高三", "未标注"]
TARGET_SUBJECTS = ["语文", "数学", "英语", "物理", "化学", "生物", "历史", "道法", "地理", "科学"]
# 学科实际开课学段（避免把「物理·一年级」这类不存在的格计入缺口）
APPLICABLE = {
    "语文": GRADES[:12], "数学": GRADES[:12], "英语": GRADES[:12],
    "物理": ["八年级", "九年级", "高一", "高二", "高三"],
    "化学": ["九年级", "高一", "高二", "高三"],
    "生物": ["七年级", "八年级", "九年级", "高一", "高二"],
    "历史": ["七年级", "八年级", "九年级", "高一", "高二", "高三"],
    "道法": ["七年级", "八年级", "九年级"],
    "地理": ["七年级", "八年级", "九年级", "高一", "高二"],
    "科学": ["三年级", "四年级", "五年级", "六年级", "七年级", "八年级", "九年级"],
}


def collect(min_n):
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=180000")
    cells = {}
    for subj, grade, n in conn.execute(
            """SELECT COALESCE(NULLIF(r.subject,''),'未标注') s,
                      COALESCE(NULLIF(r.grade,''),'未标注') g, COUNT(*) n
               FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
               WHERE q.pickable=1 GROUP BY s,g"""):
        cells[(subj, grade)] = n
    qtypes = dict(conn.execute("SELECT qtype, COUNT(*) FROM questions WHERE pickable=1 GROUP BY qtype").fetchall())
    diffs = dict(conn.execute("SELECT difficulty, COUNT(*) FROM questions WHERE pickable=1 GROUP BY difficulty").fetchall())
    total = sum(cells.values())
    subjects = sorted({s for s, _ in cells}, key=lambda x: (-sum(v for (s, _), v in cells.items() if s == x), x))
    grades = [g for g in GRADES if any((s, g) in cells for s in subjects)] + \
             [g for g in {g for _, g in cells} if g not in GRADES]
    matrix = {s: {g: cells.get((s, g), 0) for g in grades} for s in subjects}
    applicable_cells = [(s, g) for s in TARGET_SUBJECTS for g in APPLICABLE[s]]
    target_hit = sum(1 for s, g in applicable_cells if cells.get((s, g), 0) >= min_n)
    gaps = [(s, g, cells.get((s, g), 0)) for s, g in applicable_cells
            if cells.get((s, g), 0) < min_n]
    gaps.sort(key=lambda x: x[2])
    unlabeled = conn.execute(
        """SELECT COUNT(*) FROM questions q LEFT JOIN resources r ON r.id=q.resource_id
           WHERE q.pickable=1 AND (COALESCE(NULLIF(r.subject,''),'')=''
                                   OR COALESCE(NULLIF(r.grade,''),'')='')""").fetchone()[0]
    conn.close()
    return {
        "at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "total": total, "threshold": min_n, "subjects": subjects, "grades": grades,
        "matrix": matrix, "qtypes": qtypes, "difficulties": diffs,
        "target_cells": len(applicable_cells), "target_hit": target_hit,
        "coverage_rate": round(target_hit / float(len(applicable_cells)), 4),
        "gaps": gaps, "unlabeled": unlabeled,
    }


def render(d):
    gs = d["grades"]
    rows = []
    for s in d["subjects"]:
        tds = []
        for g in gs:
            n = d["matrix"][s][g]
            cls = "" if n == 0 else ("low" if n < d["threshold"] else "ok")
            tds.append('<td class="%s">%s</td>' % (cls, format(n, ",") if n else "—"))
        rows.append("<tr><th>%s</th>%s<td class='tot'>%s</td></tr>" %
                    (html.escape(s), "".join(tds), format(sum(d["matrix"][s].values()), ",")))
    gap_rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" %
                       (html.escape(s), html.escape(g), format(n, ","))
                       for s, g, n in d["gaps"][:40])
    return """<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8">
<title>题库学科/学段覆盖度</title><style>
body{font:14px/1.6 system-ui,"Microsoft YaHei",sans-serif;color:#1e293b;max-width:1200px;margin:24px auto;padding:0 16px}
h1{font-size:22px}table{border-collapse:collapse;width:100%%;margin:14px 0;font-size:12.5px}
th,td{border:1px solid #e2e8f0;padding:6px 8px;text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left;background:#f8fafc}
tr:last-child td{background:#f8fafc;font-weight:600}
td.ok{background:#ecfdf5;color:#065f46}td.low{background:#fffbeb;color:#92400e}
.kpi{display:flex;gap:16px;flex-wrap:wrap}.card{background:#f8fafc;border:1px solid #e2e8f0;
border-radius:8px;padding:10px 16px;min-width:150px}.card b{display:block;font-size:20px}
.small{color:#64748b;font-size:12px}
</style><h1>题库学科 / 学段覆盖度</h1>
<p class="small">统计时间 %s ｜ 在池题总数 %s ｜ 口径：questions.pickable=1，学科/学段取 resources 表；
单格达标阈值 %s 题（绿=达标，黄=偏少，—=空白）；达标/缺口仅统计学科实际开课学段（共 %d 格）</p>
<div class="kpi"><div class="card"><b>%s</b>目标格达标</div>
<div class="card"><b>%.1f%%</b>覆盖率</div>
<div class="card"><b>%s</b>缺口格数</div>
<div class="card"><b>%s</b>未标学科题</div></div>
<h2>学科 × 学段矩阵</h2><table><tr><th>学科</th>%s<th>合计</th></tr>%s</table>
<h2>题型 / 难度</h2><p>题型：%s ｜ 难度：%s</p>
<h2>优先补题缺口（前 40）</h2><table><tr><th>学科</th><th>学段</th><th>现有题数</th></tr>%s</table>
</html>""" % (
        d["at"], format(d["total"], ","), format(d["threshold"], ","),
        d["target_cells"],
        "%d/%d" % (d["target_hit"], d["target_cells"]), d["coverage_rate"] * 100,
        len(d["gaps"]), format(d["unlabeled"], ","),
        "".join("<th>%s</th>" % html.escape(g) for g in gs), "".join(rows),
        "、".join("%s %s" % (k, format(v, ",")) for k, v in d["qtypes"].items()),
        "、".join("%s %s" % (k, format(v, ",")) for k, v in d["difficulties"].items()),
        gap_rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--min", type=int, default=2000)
    a = ap.parse_args()
    d = collect(a.min)
    print("在池 %s 题；目标格 %d/%d（%.1f%%）；缺口 %d 格；未标学科 %s 题" %
          (format(d["total"], ","), d["target_hit"], d["target_cells"],
           d["coverage_rate"] * 100, len(d["gaps"]), format(d["unlabeled"], ",")))
    print("题型:", d["qtypes"], "难度:", d["difficulties"])
    print("缺口前 8:", d["gaps"][:8])
    if a.apply:
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        with open(OUT_HTML, "w", encoding="utf-8") as f:
            f.write(render(d))
        print("已落盘:", OUT_JSON, OUT_HTML)


if __name__ == "__main__":
    main()
