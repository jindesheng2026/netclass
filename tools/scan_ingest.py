#!/usr/bin/env python3
"""扫描件 PDF 入口（P2-2）。

判定：PyMuPDF 取每页文本字符数；< 120 字/页归为扫描件/图片版，
不得走现有文本层解析器（会把整页当空题或吞图），需 PaddleOCR-VL。

用法：
  python tools\\scan_ingest.py check --limit 200            在库 PDF 扫描件体检
  python tools\\scan_ingest.py probe <file.pdf>             单文件判定与建议
  python tools\\scan_ingest.py enqueue <file.pdf> --subject 数学   进待办队列(status=needs_vl)
  python tools\\scan_ingest.py install-hint                 输出官方安装/部署命令
"""
import argparse
import datetime
import json
import os
import sqlite3
import sys
import time

_T0 = time.time()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402
import pymupdf  # noqa: E402

DB = config.DB_PATH
MEDIA_OUT = os.path.join(ROOT, "data")
VENV_PY = os.path.join(ROOT, ".venv_vl", "Scripts", "python.exe")
THRESH = 120  # 每页文本字符数阈值，低于此判扫描件


def page_stats(path, max_pages=4):
    doc = pymupdf.open(path)
    n = len(doc)
    pages = min(n, max_pages)
    chars = [len((doc[i].get_text() or "").strip()) for i in range(pages)]
    avg = sum(chars) / max(1, pages)
    return {"pages": n, "sampled": pages, "chars_per_page": round(avg, 1),
            "scanned": avg < THRESH, "sample": chars}


def check(limit):
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id,name,path,text_len,parse_status,question_count FROM resources "
        "WHERE lower(path) LIKE '%.pdf' AND parse_status='parsed' "
        "ORDER BY (CASE WHEN text_len IS NULL THEN 0 ELSE text_len END) ASC LIMIT ?", (limit,)).fetchall()
    scanned, ok = [], 0
    for r in rows:
        p = r["path"]
        if not p or not os.path.exists(p):
            continue
        try:
            st = page_stats(p, 3)
        except Exception:
            continue
        if st["scanned"]:
            scanned.append((r["id"], r["name"][:48], st))
        else:
            ok += 1
    print("抽查 %d 份 PDF：文本层正常 %d，疑似扫描/图片版 %d" % (len(rows), ok, len(scanned)))
    for rid, name, st in scanned[:20]:
        print("  卷%-7d %-50s %d页 %s字/页" % (rid, name, st["pages"], st["chars_per_page"]))
    conn.close()


def enqueue(path, subject="", grade="", stage=""):
    if not os.path.exists(path):
        raise SystemExit("文件不存在：" + path)
    st = page_stats(path, 4)
    conn = sqlite3.connect(DB, timeout=180)
    conn.execute("PRAGMA busy_timeout=180000")
    rid = max([r[0] for r in conn.execute("SELECT MAX(rid) FROM ingest_pending")] +
              [r[0] for r in conn.execute("SELECT MAX(id) FROM resources")] or [0]) + 1
    msg = ("扫描件入口判定：%d 页，均值 %s 字/页（阈值 %d）；需完整 PaddleOCR-VL 流程"
           "（PP-DocLayoutV4 版面分析 + VLM 识别）" % (st["pages"], st["chars_per_page"], THRESH))
    conn.execute("""INSERT INTO ingest_pending
        (rid,name,subject,stage,grade,category,nq,n_dup,dup_detail,payload,
         parse_status,parse_msg,quality,difficulty,status,created_at,decided_at)
        VALUES(?,?,?,?,?,'',0,0,'','','needs_vl',?,NULL,NULL,'needs_vl',?,NULL)""",
        (rid, os.path.basename(path), subject or None, stage or None, grade or None,
         msg, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    print("已入待办队列 rid=%d，status=needs_vl" % rid)
    print(json.dumps(st, ensure_ascii=False))


def scan_all(enqueue_scanned=False):
    """全量 PDF 文本层/扫描件分流；结果落盘 data/扫描件清单.json/.html。"""
    import concurrent.futures
    import html as _html
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id,name,path,question_count FROM resources "
        "WHERE lower(path) LIKE '%.pdf' ORDER BY id").fetchall()
    jobs = [(r["id"], r["name"], r["path"], r["question_count"])
            for r in rows if r["path"] and os.path.exists(r["path"])]
    missing = len(rows) - len(jobs)

    def work(job):
        try:
            return job[0], job[1], job[2], job[3], page_stats(job[2], 4)
        except Exception:
            return job[0], job[1], job[2], job[3], None

    scanned, ok, fail = [], 0, 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for i, (rid, name, path, nq, st) in enumerate(ex.map(work, jobs), 1):
            if st is None:
                fail += 1
            elif st["scanned"]:
                scanned.append({"rid": rid, "name": name, "path": path,
                                "question_count": nq, **st})
            else:
                ok += 1
            if i % 3000 == 0:
                print("已体检 %d/%d，扫描件 %d（%.0fs）"
                      % (i, len(jobs), len(scanned), time.time() - _T0), flush=True)
    enqueued = 0
    if enqueue_scanned and scanned:
        existing = {r[0] for r in conn.execute(
            "SELECT name FROM ingest_pending WHERE status='needs_vl'")}
        next_rid = max([r[0] for r in conn.execute("SELECT MAX(rid) FROM ingest_pending")]
                       + [r[0] for r in conn.execute("SELECT MAX(id) FROM resources")] or [0]) + 1
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for s in scanned:
            if s["name"] in existing:
                continue
            msg = ("全量体检判定扫描件：%d 页，均值 %s 字/页（阈值 %d）；需完整 "
                   "PaddleOCR-VL 流程（PP-DocLayoutV4 + VLM）" %
                   (s["pages"], s["chars_per_page"], THRESH))
            conn.execute("""INSERT INTO ingest_pending
                (rid,name,subject,stage,grade,category,nq,n_dup,dup_detail,payload,
                 parse_status,parse_msg,quality,difficulty,status,created_at,decided_at)
                VALUES(?,?,NULL,NULL,NULL,'',?,0,'','','needs_vl',?,NULL,NULL,'needs_vl',?,NULL)""",
                (next_rid, s["name"], s["question_count"] or 0, msg, now))
            next_rid += 1
            existing.add(s["name"])
            enqueued += 1
        conn.commit()
    conn.close()
    out = {"at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
           "total_pdf": len(rows), "checked": len(jobs), "missing": missing,
           "text_layer": ok, "scanned": len(scanned), "failed": fail,
           "enqueued": enqueued, "threshold": THRESH, "items": scanned}
    jp = os.path.join(MEDIA_OUT, "扫描件清单.json")
    hp = os.path.join(MEDIA_OUT, "扫描件清单.html")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    tr = "".join("<tr><td>%d</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>"
                 % (s["rid"], _html.escape(s["name"][:80]), s["pages"],
                    s["chars_per_page"], _html.escape(s["path"][:110]))
                 for s in scanned[:200])
    with open(hp, "w", encoding="utf-8") as f:
        f.write("""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8">
<title>PDF 扫描件体检清单</title><style>
body{font:14px/1.6 system-ui,"Microsoft YaHei",sans-serif;color:#1e293b;max-width:1200px;margin:24px auto;padding:0 16px}
table{border-collapse:collapse;width:100%%;font-size:12px}th,td{border:1px solid #e2e8f0;padding:5px 7px;text-align:left}
th{background:#f8fafc}.small{color:#64748b}
</style><h1>PDF 文本层 / 扫描件全量体检</h1>
<p class="small">%s ｜ PDF 总数 %s ｜ 实检 %s ｜ 文本层正常 %s ｜ 疑似扫描件 %s ｜ 入 needs_vl 队列 %s ｜ 阈值 &lt;%d 字/页（取前 4 页均值）</p>
<table><tr><th>卷号</th><th>文件名</th><th>页数</th><th>字/页</th><th>路径</th></tr>%s</table>
</html>""" % (out["at"], format(len(rows), ","), format(len(jobs), ","),
               format(ok, ","), format(len(scanned), ","), format(enqueued, ","),
               THRESH, tr))
    print("完成：PDF %d，实检 %d，文本层 %d，扫描件 %d，入队 %d，耗时 %.1fs"
          % (len(rows), len(jobs), ok, len(scanned), enqueued, time.time() - _T0), flush=True)
    print("报告:", jp, hp)


def ocr_page(path, page_no=1, dpi=150):
    """本地 RapidOCR 页级文本预览（不替代版面分析+VLM，仅给扫描件文本兜底）。"""
    import subprocess
    if not os.path.exists(VENV_PY):
        raise SystemExit("未找到 .venv_vl，请先安装 RapidOCR")
    doc = pymupdf.open(path)
    px = doc[page_no - 1].get_pixmap(matrix=pymupdf.Matrix(dpi / 72.0, dpi / 72.0))
    tmp = os.path.join(MEDIA_OUT, "_scan_ocr_tmp.png")
    px.save(tmp)
    code = ("import sys,json,numpy as np;from PIL import Image;from rapidocr import RapidOCR;"
            "r=RapidOCR()(np.array(Image.open(sys.argv[1]).convert('RGB')));"
            "print(json.dumps({'texts':list(r.txts or []),"
            "'scores':[round(float(x),3) for x in (r.scores or [])]},ensure_ascii=False))")
    out = subprocess.check_output([VENV_PY, "-c", code, tmp], stderr=subprocess.DEVNULL)
    d = json.loads(out.decode().strip())
    print("页 %d/%d OCR 行 %d，均置信 %.3f"
          % (page_no, len(doc), len(d["texts"]),
             sum(d["scores"]) / max(1, len(d["scores"]))))
    print("\n".join(d["texts"][:40]))


def hint():
    print("""PaddleOCR-VL 官方部署（2026 现行 1.8 / PaddleOCR 3.8）：
1) GPU 服务器推荐 Docker（需 CUDA 12.6+）:
   docker run -it --gpus all --network host --user root \\
     ccr-2vdh3abv-pub.cnc.bj.baidubce.com/paddlepaddle/paddleocr-vl:paddleocr3.8-nvidia-gpu /bin/bash
2) Windows x64 CPU 手动安装（独立 venv，勿污染本站依赖）:
   python -m venv .venv_vl
   .venv_vl\\Scripts\\python -m pip install paddlepaddle==3.2.1 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/
   .venv_vl\\Scripts\\python -m pip install -U "paddleocr[doc-parser]>=3.8.0,<3.9.0"
   .venv_vl\\Scripts\\python -m paddleocr doc_parser -i <扫描件.pdf> -o ./vl_out
3) 高速推理可选 vLLM 服务（8118 端口），再设环境变量 VL_OCR_URL=http://127.0.0.1:8118/parse
   供 tools/vl_formula.py recognize 与批量公式回填调用。
注意：必须用「版面分析 + VLM」完整流程；单独跑 VLM 组件会产生大量幻觉。""")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("check", "probe", "enqueue", "install-hint",
                                    "scan-all", "ocr-page"))
    ap.add_argument("path", nargs="?")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--subject", default="")
    ap.add_argument("--grade", default="")
    ap.add_argument("--stage", default="")
    ap.add_argument("--enqueue", action="store_true")
    ap.add_argument("--page", type=int, default=1)
    ap.add_argument("--dpi", type=int, default=150)
    a = ap.parse_args()
    if a.cmd == "check":
        check(a.limit)
    elif a.cmd == "install-hint":
        hint()
    elif a.cmd == "scan-all":
        scan_all(a.enqueue)
    elif a.cmd == "ocr-page":
        if not a.path:
            raise SystemExit("请给 PDF 路径")
        ocr_page(a.path, a.page, a.dpi)
    else:
        if not a.path:
            raise SystemExit("请给 PDF 路径")
        st = page_stats(a.path, 4)
        print(json.dumps(st, ensure_ascii=False))
        if a.cmd == "enqueue":
            enqueue(a.path, a.subject, a.grade, a.stage)
        else:
            print("判定：%s" % ("扫描件 → 需 PaddleOCR-VL 完整流程" if st["scanned"] else "文本层 PDF → 走现有解析器"))


if __name__ == "__main__":
    main()
