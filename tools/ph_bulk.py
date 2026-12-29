# -*- coding: utf-8 -*-
"""初中物理资料全量扫描（多进程并行）。

  python tools/ph_bulk.py            # 续跑
  python tools/ph_bulk.py --restart
  python tools/ph_bulk.py --workers 8
结果：data/ph_scan.jsonl（追加），断点 data/ph_scan_done.txt
"""
import os, sys, json, time
from multiprocessing import Pool

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)

SRC = r"E:\BaiduNetdiskDownload\初中整理266"
OUT = os.path.join(ROOT, "data", "ph_scan.jsonl")
DONE = os.path.join(ROOT, "data", "ph_scan_done.txt")

SCOPE = [
    ("八年级", "上册", r"八年级\八年级上册\八上物理"),
    ("八年级", "下册", r"八年级\八年级下册\八下物理"),
    ("九年级", "上册", r"九年级\九年级上册(1)\九上物理"),
    ("九年级", "下册", r"九年级\九年级下册(1)\九下物理"),
    ("九年级", "中考", r"九年级\中考专项\物理中考专项"),
]


def work(args):
    rel, grade, term, path = args
    import ph_scan as P
    try:
        return P.analyze(rel, grade, term, path)
    except Exception as e:
        return dict(rel=rel, name=os.path.basename(path), grade=grade, term=term, tl=0, nq=0, nans=0,
                    imgs=0, ver="", ver_src="", city="", city_src="", cat="其他",
                    gate="failed", msg="异常:%s" % str(e)[:60])


def main():
    workers = 8
    if "--workers" in sys.argv:
        workers = int(sys.argv[sys.argv.index("--workers") + 1])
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
    print("待扫 pdf/docx %d，doc %d（已完成 %d），进程 %d" % (len(todo), len(docs), len(done), workers), flush=True)
    t0 = time.time()
    fo = open(OUT, "a", encoding="utf-8"); fd = open(DONE, "a", encoding="utf-8")

    def save(r, p):
        fo.write(json.dumps(r, ensure_ascii=False) + "\n"); fo.flush()
        fd.write(p + "\n"); fd.flush()

    n = 0
    if todo:
        with Pool(workers) as pool:
            for r in pool.imap_unordered(work, todo, chunksize=4):
                save(r, os.path.join(SRC, r["rel"]))
                n += 1
                if n % 100 == 0:
                    print("  %d/%d  %.2fs/份  %s" % (n, len(todo), (time.time() - t0) / n, r["name"][:38]), flush=True)
    for it in docs:
        save(work(it), it[3]); n += 1
    print("完成 %d 份，%.0f 秒" % (n, time.time() - t0))


if __name__ == "__main__":
    main()
