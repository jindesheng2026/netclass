# -*- coding: utf-8 -*-
"""初中数学资料全量扫描（6 进程并行）。

  python tools/math_bulk.py              # 全量（pdf/docx 并行，doc 串行）
  python tools/math_bulk.py --limit 200
  python tools/math_bulk.py --restart
结果：data/math_scan.jsonl（追加），断点 data/math_scan_done.txt
"""
import os, re, sys, json, time, hashlib
from multiprocessing import Pool

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)

SRC = r"E:\BaiduNetdiskDownload\初中整理266"
OUT = os.path.join(ROOT, "data", "math_scan.jsonl")
DONE = os.path.join(ROOT, "data", "math_scan_done.txt")
MEDIA = os.path.join(ROOT, "data", "_math_tmp")

SCOPE = [
    ("七年级", "上册", r"七年级\七年级上册\新七上数学"),
    ("七年级", "下册", r"七年级\七年级下册\七下数学"),
    ("八年级", "上册", r"八年级\八年级上册\八上数学"),
    ("八年级", "下册", r"八年级\八年级下册\八下数学"),
    ("九年级", "上册", r"九年级\九年级上册(1)\九上数学"),
    ("九年级", "下册", r"九年级\九年级下册(1)\九下数学"),
    ("九年级", "中考", r"九年级\中考专项\数学中考专项"),
]


def work(args):
    rel, grade, term, path = args
    import math_scan as M
    try:
        r = M.analyze(rel, grade, term, path)
    except Exception as e:
        r = dict(rel=rel, name=os.path.basename(path), grade=grade, term=term, tl=0, nq=0, nans=0,
                 imgs=0, ver="", ver_src="", city="", city_src="", cat="其他",
                 gate="failed", msg="异常:%s" % str(e)[:60])
    return r


def main():
    limit = 0
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    done = set()
    if "--restart" not in sys.argv and os.path.exists(DONE):
        done = set(x.strip() for x in open(DONE, encoding="utf-8") if x.strip())
    todo, docs = [], []
    for grade, term, rel in SCOPE:
        base = os.path.join(SRC, rel)
        for dp, _, fs in os.walk(base):
            for f in fs:
                if not f.lower().endswith((".pdf", ".docx", ".doc")):
                    continue
                p = os.path.join(dp, f)
                if p in done:
                    continue
                item = (os.path.relpath(p, SRC), grade, term, p)
                (docs if f.lower().endswith(".doc") else todo).append(item)
    todo.sort(); docs.sort()
    if limit:
        todo, docs = todo[:limit], []
    print("待扫 pdf/docx %d 份，doc %d 份（已完成 %d）" % (len(todo), len(docs), len(done)), flush=True)
    t0 = time.time()
    fo = open(OUT, "a", encoding="utf-8")
    fd = open(DONE, "a", encoding="utf-8")

    def save(r, p):
        fo.write(json.dumps(r, ensure_ascii=False) + "\n"); fo.flush()
        fd.write(p + "\n"); fd.flush()

    n = 0
    if todo:
        with Pool(6) as pool:
            for r in pool.imap_unordered(work, todo, chunksize=4):
                save(r, os.path.join(SRC, r["rel"]))
                n += 1
                if n % 50 == 0:
                    print("  %d/%d  %.2fs/份  %s" % (n, len(todo), (time.time() - t0) / n, r["name"][:38]), flush=True)
    for item in docs:
        save(work(item), item[3]); n += 1
    print("完成 %d 份，%.0f 秒" % (n, time.time() - t0))


if __name__ == "__main__":
    main()
