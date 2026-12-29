# -*- coding: utf-8 -*-
"""探测师梦圆 banben/<id>.html 的页面标题，建立 版本名->id 索引"""
import concurrent.futures as cf
import json, os, re, sys, time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "textbook_banben_index.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"


def head(i):
    u = "https://www.shimengyuan.com/banben/%d.html" % i
    try:
        rq = urllib.request.Request(u, headers={"User-Agent": UA})
        h = urllib.request.urlopen(rq, timeout=20).read().decode("utf-8", "ignore")
        m = re.search(r"<title>([^<]*)</title>", h)
        t = m.group(1).strip() if m else ""
        return i, t, len(h)
    except Exception as e:
        return i, "ERR:%s" % e, 0


def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    ids = list(range(a, b + 1))
    res = {}
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for i, t, n in ex.map(head, ids):
            res[i] = t
    old = {}
    if os.path.exists(OUT):
        old = json.load(open(OUT, encoding="utf-8"))
    old.update({str(k): v for k, v in res.items()})
    json.dump(old, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hit = {k: v for k, v in res.items() if re.search(r"初中(数学|物理|化学|科学)", v)}
    print("探测 %d 页，初中数学/物理/化学 %d 页" % (len(ids), len(hit)))
    for k in sorted(hit):
        print("  %d  %s" % (k, hit[k]))


if __name__ == "__main__":
    main()
