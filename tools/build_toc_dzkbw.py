# -*- coding: utf-8 -*-
"""用电子课本网(dzkbw)补齐师梦圆缺失的册次（化学全部、人教版数学九年级等）

结果合并进 data/textbook_toc.json
"""
import json, os, re, time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "textbook_toc.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"

# 版本|学科|册  ->  dzkbw 路径（不带 /001.htm）
SRC = {
    "人教版|化学|9s": "rjb/huaxue/xc9s_2024",
    "人教版|化学|9x": "rjb/huaxue/xc9x_2025",
    "沪教版|化学|9s": "hjb/huaxue/9s",
    "沪教版|化学|9x": "hjb/huaxue/9x",
    "人教版|数学|9s": "rjb/shuxue/xc9s_2025",
    "人教版|数学|9x": "rjb/shuxue/xc9x_2025",
    "人教版|数学|8x": "rjb/shuxue/xc8x_2025",
}

CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def cn2int(s):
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


def grab(path, tries=3):
    u = "http://www.dzkbw.com/books/%s/001.htm" % path
    last = None
    for i in range(tries):
        try:
            rq = urllib.request.Request(u, headers={"User-Agent": UA})
            return urllib.request.urlopen(rq, timeout=25).read().decode("gb18030", "ignore")
        except Exception as e:
            last = e
            time.sleep(3 * (i + 1))
    raise last


def parse(h):
    out, seen = [], set()
    for m in re.finditer(r"<B>(第(?:\d+|[一二三四五六七八九十]+)\s*(?:单元|章)\s*[^<]{1,30})</B>", h):
        t = re.sub(r"\s+", " ", m.group(1)).strip()
        mm = re.match(r"^第(\d+|[一二三四五六七八九十]+)\s*(单元|章)\s*(.+)$", t)
        if not mm:
            continue
        ch, kind, nm = cn2int(mm.group(1)), mm.group(2), mm.group(3).strip()
        if ch and nm and ch not in seen:
            seen.add(ch)
            out.append({"ch": ch, "name": nm, "kind": kind})
    return out


def main():
    data = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    for key, path in SRC.items():
        try:
            h = grab(path)
            items = parse(h)
            if items:
                data[key] = items
                print("√ %-20s %d 条  %s" % (key, len(items),
                      " / ".join("第%d%s %s" % (x["ch"], x["kind"], x["name"]) for x in items[:4])))
            else:
                print("× %-20s 页面无单元/章标记" % key)
        except Exception as e:
            print("× %-20s %s" % (key, e))
        time.sleep(2)
        json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("合计 %d 册 → %s" % (len(data), OUT))


if __name__ == "__main__":
    main()
