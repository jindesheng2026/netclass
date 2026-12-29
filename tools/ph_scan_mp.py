# -*- coding: utf-8 -*-
"""初中物理资料全量扫描（多进程并行版）

与 ph_scan.py 解析逻辑完全一致，只把「逐份抽取」改为多进程并行。
14 核机器默认开 8 个进程，实测速度约是单线程版的 5~7 倍。

用法：
  python tools/ph_scan_mp.py                 # 全量
  python tools/ph_scan_mp.py --limit 100     # 只扫 100 份
  python tools/ph_scan_mp.py --workers 12    # 指定并行进程数
  python tools/ph_scan_mp.py --restart       # 忽略断点

输出与断点沿用原有文件，可与 ph_scan.py 交替使用：
  data/ph_scan.jsonl
  data/ph_scan_done.txt
"""
import os
import sys
import json
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph_scan as P


def _work(item):
    rel, g, t, p = item
    try:
        return P.analyze(rel, g, t, p)
    except Exception as e:
        return dict(rel=rel, name=os.path.basename(p), grade=g, term=t, tl=0, nq=0, nans=0,
                    imgs=0, ver="", ver_src="", city="", city_src="", cat="其他",
                    gate="failed", msg="异常:%s" % str(e)[:60])


def build_todo(limit, restart):
    done = set()
    if not restart and os.path.exists(P.DONE):
        done = set(x.strip() for x in open(P.DONE, encoding="utf-8") if x.strip())
    todo = []
    for grade, term, rel in P.SCOPE:
        base = os.path.join(P.SRC, rel)
        for dp, _, fs in os.walk(base):
            for f in fs:
                if not f.lower().endswith((".pdf", ".docx", ".doc")):
                    continue
                p = os.path.join(dp, f)
                if p in done:
                    continue
                todo.append((os.path.relpath(p, P.SRC), grade, term, p))
    todo.sort()
    if limit:
        todo = todo[:limit]
    return todo, len(done)


def main():
    from concurrent.futures import ProcessPoolExecutor, as_completed

    limit = 0
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])

    workers = max(1, min((os.cpu_count() or 4) - 2, 8))
    if "--workers" in sys.argv:
        workers = int(sys.argv[sys.argv.index("--workers") + 1])

    todo, ndone = build_todo(limit, "--restart" in sys.argv)
    print("待扫 %d 份（已完成 %d），并行 %d 进程" % (len(todo), ndone, workers), flush=True)

    t0 = time.time()
    n = 0
    with open(P.OUT, "a", encoding="utf-8") as fo, \
         open(P.DONE, "a", encoding="utf-8") as fd, \
         ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(_work, it): it for it in todo}
        for fu in as_completed(futs):
            r = fu.result()
            fo.write(json.dumps(r, ensure_ascii=False) + "\n")
            fo.flush()
            fd.write(futs[fu][3] + "\n")
            fd.flush()
            n += 1
            if n % 20 == 0:
                print("  %d/%d  %.1fs/份" % (n, len(todo), (time.time() - t0) / n), flush=True)

    print("完成 %d 份，%.0f 秒" % (n, time.time() - t0))


if __name__ == "__main__":
    main()