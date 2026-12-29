# -*- coding: utf-8 -*-
"""抓取师梦圆 banben 页并解析为教材章节目录

输出 data/textbook_toc.json:
  { "版本|学科|7s": [ {"ch":1, "name":"有理数", "kind":"章"}, ... ] }
"""
import concurrent.futures as cf
import time
import html as H
import json, os, re
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTMLDIR = os.path.join(ROOT, "data", "_toc_html")
OUT = os.path.join(ROOT, "data", "textbook_toc.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"

PAGES = {
    426: ("人教版", "数学"), 427: ("北师大版", "数学"), 428: ("苏科版", "数学"),
    429: ("华东师大版", "数学"), 430: ("浙教版", "数学"), 431: ("沪科版", "数学"),
    432: ("湘教版", "数学"), 433: ("冀教版", "数学"), 434: ("鲁教版（五四制）", "数学"),
    435: ("沪教版（五四制）", "数学"), 436: ("青岛版", "数学"), 437: ("北京版", "数学"),
    438: ("人教版（五四制）", "数学"),
    450: ("人教版", "物理"), 451: ("苏科版", "物理"), 452: ("沪科版", "物理"),
    453: ("沪粤版", "物理"), 454: ("教科版", "物理"), 455: ("北师大版", "物理"),
    456: ("北师大版（北京）", "物理"), 457: ("沪科版（五四制）", "物理"),
    458: ("鲁科版（五四制）", "物理"),
    459: ("人教版", "化学"), 460: ("科粤版", "化学"), 461: ("沪教版", "化学"),
    462: ("沪科版（五四制）", "化学"), 463: ("鲁教版", "化学"), 464: ("鲁教版（五四制）", "化学"),
    465: ("北京版", "化学"), 466: ("仁爱科普版", "化学"), 467: ("人教版（五四制）", "化学"),
}

TERM = {"七年级上册": "7s", "七年级下册": "7x", "八年级上册": "8s", "八年级下册": "8x",
        "九年级上册": "9s", "九年级下册": "9x",
        "六年级上册": "6s", "六年级下册": "6x",
        # 沪科版物理、北师大(北京)物理按"全一册"编排
        "七年级全一册": "7s", "八年级全一册": "8s", "九年级全一册": "9s"}

CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def cn2int(s):
    s = s.strip()
    if not s:
        return 0
    if s.isdigit():
        return int(s)
    if s == "十":
        return 10
    if "十" in s:
        a, _, b = s.partition("十")
        return (CN.get(a, 1) if a else 1) * 10 + (CN.get(b, 0) if b else 0)
    v = 0
    for ch in s:
        v = v * 10 + CN.get(ch, 0)
    return v


def fetch(i, tries=3):
    fn = os.path.join(HTMLDIR, "banben_%d.html" % i)
    if os.path.exists(fn) and os.path.getsize(fn) > 12000:
        return i, open(fn, encoding="utf-8").read()
    u = "https://www.shimengyuan.com/banben/%d.html" % i
    last = ""
    for k in range(tries):
        try:
            rq = urllib.request.Request(u, headers={"User-Agent": UA})
            h = urllib.request.urlopen(rq, timeout=30).read().decode("utf-8", "ignore")
            if len(h) > 12000:
                open(fn, "w", encoding="utf-8").write(h)
                return i, h
            last = h
        except Exception:
            pass
        time.sleep(3)
    return i, last


def parse(h):
    """按册切分，返回 {term: [ {ch,name,kind} ]}"""
    # 册次块：<h3 class='layui-colla-title'><a ...>七年级上册</a></h3>
    marks = [(m.start(), m.group(1).strip())
             for m in re.finditer(r"<h3 class='layui-colla-title'><a[^>]*>([^<]+)</a></h3>", h)]
    res = {}
    for idx, (pos, name) in enumerate(marks):
        term = TERM.get(name)
        if not term:
            continue
        end = marks[idx + 1][0] if idx + 1 < len(marks) else len(h)
        seg = h[pos:end]
        items = []
        for m in re.finditer(r"class='[^']*njkw-zhang[^']*'><a[^>]*>([^<]+)</a>", seg):
            t = H.unescape(m.group(1)).strip()
            t = re.sub(r"\s+", " ", t)
            mm = re.match(r"^第(\d+|[一二三四五六七八九十]+)\s*(章|单元)\s*(.+)$", t)
            if mm:
                ch = cn2int(mm.group(1))
                kind = mm.group(2)
                nm = mm.group(3).strip()
                if ch and nm:
                    items.append({"ch": ch, "name": nm, "kind": kind})
            elif t.startswith("绪") or t.startswith("开启") or "探索之旅" in t:
                items.append({"ch": 0, "name": t, "kind": "绪"})
        if items:
            res[term] = items
    return res


def main():
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT, encoding="utf-8"))
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        pages = dict(ex.map(fetch, PAGES))
    for i, (ver, subj) in PAGES.items():
        h = pages.get(i, "")
        if not h:
            print("× %-22s 无页面" % ("%s %s" % (ver, subj)))
            continue
        toc = parse(h)
        if not toc:
            print("× %-22s 解析为空" % ("%s %s" % (ver, subj)))
            continue
        for term, items in toc.items():
            data["%s|%s|%s" % (ver, subj, term)] = items
        brief = "  ".join("%s%+d" % (t, len(v)) for t, v in sorted(toc.items()))
        print("√ %-22s %s" % ("%s %s" % (ver, subj), brief))
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n合计 %d 个册次 → %s" % (len(data), OUT))


if __name__ == "__main__":
    main()

