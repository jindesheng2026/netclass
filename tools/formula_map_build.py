#!/usr/bin/env python3
"""全库公式图 MD5 索引 + 确定性识别词典构建（P2-1）。

需要用装了 rapidocr 的隔离解释器运行：
  .venv_vl\\Scripts\\python.exe tools\\formula_map_build.py index
  .venv_vl\\Scripts\\python.exe tools\\formula_map_build.py build --top 1500
  .venv_vl\\Scripts\\python.exe tools\\formula_map_build.py verify <md5> <linear>
"""
import argparse
import base64
import concurrent.futures
import datetime
import hashlib
import html
import json
import os
import re
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import config  # noqa: E402
import formula_geom  # noqa: E402
from vl_formula import MAP_PATH, latex_to_linear, save_map  # noqa: E402

DB = config.DB_PATH
MEDIA = config.MEDIA_DIR
INDEX_PATH = os.path.join(ROOT, "data", "formula_md5_index.json")
REVIEW_HTML = os.path.join(ROOT, "data", "formula_candidates_review.html")
IMG_RE = re.compile(r"【IMG:([^】]+)】")


def key_to_path(key):
    rid, fn = key.split("|", 1)
    return os.path.join(MEDIA, rid, fn)


def build_index():
    t0 = time.time()
    conn = sqlite3.connect(DB, timeout=180)
    conn.execute("PRAGMA busy_timeout=180000")
    refs = {}
    for rid, stem, ana in conn.execute(
            "SELECT resource_id,stem,analysis FROM questions WHERE pickable=1 "
            "AND (stem LIKE '%【IMG:%' OR analysis LIKE '%【IMG:%')"):
        r = str(rid)
        for fn in IMG_RE.findall((stem or "") + "\n" + (ana or "")):
            k = r + "|" + fn
            refs[k] = refs.get(k, 0) + 1
    conn.close()
    eq = {}
    for k in refs:
        p = key_to_path(k)
        root, _ = os.path.splitext(p)
        if os.path.exists(root + ".wmf") or os.path.exists(root + ".emf"):
            eq[k] = refs[k]
    print("带图题引用唯一文件 %d，其中公式裁图 %d（%.1fs）"
          % (len(refs), len(eq), time.time() - t0), flush=True)

    def md5_of(k):
        p = key_to_path(k)
        try:
            with open(p, "rb") as f:
                return hashlib.md5(f.read()).hexdigest()
        except OSError:
            return ""

    files, cnt, sample = {}, {}, {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for k, h in zip(eq, ex.map(md5_of, eq)):
            if not h:
                continue
            files[k] = h
            cnt[h] = cnt.get(h, 0) + eq[k]
            if h not in sample:
                sample[h] = k
    out = {"at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
           "files": files, "md5_count": cnt, "md5_sample": sample}
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("索引落盘 %s：公式文件 %d，唯一 MD5 %d，总引用 %d，耗时 %.1fs"
          % (INDEX_PATH, len(files), len(cnt), sum(cnt.values()), time.time() - t0),
          flush=True)
    print("复用 Top10:", sorted(cnt.items(), key=lambda x: -x[1])[:10], flush=True)


def render_review(rows, m):
    head = ("<tr><th>MD5</th><th>复用</th><th>识别</th><th>置信</th>"
            "<th>自动核验</th><th>公式图</th></tr>")
    tr = []
    for h, res, n, k in rows[:150]:
        try:
            b64 = base64.b64encode(open(key_to_path(k), "rb").read()).decode()
            src = "data:image/png;base64," + b64
        except OSError:
            src = ""
        img = ('<img src="%s" style="max-height:90px;max-width:260px">' % src
               if src else "")
        tr.append("<tr><td><code>%s</code></td><td>%d</td><td><code>%s</code></td>"
                  "<td>%.2f</td><td>%s</td><td>%s</td></tr>"
                  % (h[:10], n, html.escape(res["linear"]), res["score"],
                     "是" if m[h].get("verified") else "待核", img))
    return """<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8">
<title>公式图识别候选核验</title><style>
body{font:13px/1.5 system-ui,"Microsoft YaHei",sans-serif;color:#1e293b;max-width:1100px;margin:24px auto;padding:0 16px}
table{border-collapse:collapse;width:100%%}th,td{border:1px solid #e2e8f0;padding:6px 8px;text-align:left}
th{background:#f8fafc}code{color:#0f766e}.small{color:#64748b}
</style><h1>公式图 → LaTeX / 线性式 候选核验</h1>
<p class="small">识别：几何分数线 + RapidOCR 3.10（.venv_vl）；自动核验仅放行「纯数字/数字分式且置信度≥0.95」。
其余候选为 verified=false，不写库；人工核对后用 <code>tools/formula_map_build.py verify &lt;md5&gt; &lt;linear&gt;</code> 放行。</p>
<table>%s%s</table></html>""" % (head, "".join(tr))


def build_map(top):
    if not os.path.exists(INDEX_PATH):
        raise SystemExit("请先运行 index")
    idx = json.load(open(INDEX_PATH, encoding="utf-8"))
    cnt, sample = idx["md5_count"], idx["md5_sample"]
    m = {}
    if os.path.exists(MAP_PATH):
        m = json.load(open(MAP_PATH, encoding="utf-8"))
    ranked = sorted(cnt.items(), key=lambda x: -x[1])[:top]
    t0 = time.time()
    rows = []
    for i, (h, n) in enumerate(ranked):
        if h in m and m[h].get("source", "").startswith("rapidocr"):
            continue
        res = formula_geom.parse(key_to_path(sample[h]))
        if not res:
            continue
        ok = formula_geom.is_auto_verifiable(res)
        m[h] = {"latex": res["latex"], "linear": res["linear"], "kind": res["kind"],
                "score": round(res["score"], 4), "count": n,
                "source": "rapidocr+geometry", "verified": ok}
        rows.append((h, res, n, sample[h]))
        if (i + 1) % 200 == 0:
            print("已处理 %d/%d，可用 %d，自动核验 %d（%.0fs）"
                  % (i + 1, len(ranked), len(rows),
                     sum(1 for r in rows if formula_geom.is_auto_verifiable(r[1])),
                     time.time() - t0), flush=True)
    save_map(m)
    rows.sort(key=lambda x: -x[2])
    with open(REVIEW_HTML, "w", encoding="utf-8") as f:
        f.write(render_review(rows, m))
    print("词典 %d 条（本次新增 %d，自动核验 %d）；核验页 %s；耗时 %.1fs"
          % (len(m), len(rows), sum(1 for r in rows if m[r[0]].get("verified")),
             REVIEW_HTML, time.time() - t0), flush=True)


def verify_one(md5, linear):
    m = {}
    if os.path.exists(MAP_PATH):
        m = json.load(open(MAP_PATH, encoding="utf-8"))
    if md5 not in m:
        raise SystemExit("词典无此 MD5：" + md5)
    m[md5]["linear"] = linear
    if not m[md5].get("latex"):
        m[md5]["latex"] = linear
    m[md5]["verified"] = True
    m[md5]["verified_by"] = "manual"
    save_map(m)
    print("已放行", md5, "->", linear)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("index", "build", "verify"))
    ap.add_argument("--top", type=int, default=1500)
    ap.add_argument("md5", nargs="?")
    ap.add_argument("linear", nargs="?")
    a = ap.parse_args()
    if a.cmd == "index":
        build_index()
    elif a.cmd == "build":
        build_map(a.top)
    else:
        if not a.md5 or not a.linear:
            raise SystemExit("verify 需要提供 md5 与 linear")
        verify_one(a.md5, a.linear)


if __name__ == "__main__":
    main()
