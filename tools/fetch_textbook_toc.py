# -*- coding: utf-8 -*-
"""从电子课本网(dzkbw.com)抓取各版本教材的章节目录，生成 data/textbook_toc.json

键：版本|学科|册次(7s/7x/8s/8x/9s/9x)
值：[{ch: 章号int, title: "第N章 XXX"}, ...]
"""
import json, os, re, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "textbook_toc.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"

# 版本代号 -> 站内中文名（dzkbw 路径代号）
VER = {
    "rjb": "人教版", "bsd": "北师大版", "sjb": "苏教版", "ljb": "鲁教版",
    "jjb": "冀教版", "zjb": "浙教版", "hjb": "沪教版", "hkb": "沪科版",
    "skb": "苏科版", "beijing": "北京版", "xjb": "湘教版", "hsd": "华东师大版",
    "qdb": "青岛版", "kyb": "科粤版", "jkb": "教科版", "lkb": "鲁科版",
}
SUBJ = {"数学": "shuxue", "物理": "wuli", "化学": "huaxue"}
BOOKS = ["7s", "7x", "8s", "8x", "9s", "9x"]

# 各学科实际存在的版本（少猜，抓不到自然跳过）
CAND = {
    "数学": ["rjb", "bsd", "sjb", "ljb", "jjb", "zjb", "hjb", "hkb", "beijing", "xjb", "hsd", "qdb"],
    "物理": ["rjb", "bsd", "hkb", "skb", "jkb", "lkb", "jjb", "hjb"],
    "化学": ["rjb", "hjb", "ljb", "kyb", "xjb", "beijing", "kxb"],
}

CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def cn2int(s):
    """中文数字转整数，支持 一~九十九"""
    s = s.strip()
    if not s:
        return 0
    if s == "十":
        return 10
    if "十" in s:
        a, _, b = s.partition("十")
        return (CN.get(a, 1) if a else 1) * 10 + (CN.get(b, 0) if b else 0)
    v = 0
    for ch in s:
        v = v * 10 + CN.get(ch, 0)
    return v


def clean_title(t):
    t = re.sub(r"[（(]\s*New\s*[)）]", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def fetch(url, tries=3):
    last = None
    for i in range(tries):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "http://www.dzkbw.com/"})
            return urllib.request.urlopen(rq, timeout=25).read().decode("gb18030", "ignore")
        except urllib.error.HTTPError as e:
            # 503/404 是站点没收录该册，重试无意义
            raise
        except Exception as e:
            last = e
            time.sleep(2 * (i + 1))
    raise last


def chapters(html):
    out = []
    for raw in re.findall(r"<B>([^<]{2,60})</B>", html):
        t = clean_title(raw)
        m = re.match(r"^第([一二三四五六七八九十]+)章\s*(.*)$", t)
        if not m:
            continue
        ch = cn2int(m.group(1))
        name = m.group(2).strip()
        if ch and name:
            out.append({"ch": ch, "title": "第%d章 %s" % (ch, name)})
    # 去重保序
    seen, res = set(), []
    for x in out:
        if x["ch"] in seen:
            continue
        seen.add(x["ch"])
        res.append(x)
    return res


def main():
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT, encoding="utf-8"))
    jobs = []
    for subj, vers in CAND.items():
        for v in vers:
            for b in BOOKS:
                jobs.append((subj, v, b))
    print("待抓 %d 个册次" % len(jobs), flush=True)
    for i, (subj, v, b) in enumerate(jobs, 1):
        key = "%s|%s|%s" % (VER[v], subj, b)
        if data.get(key):
            continue
        url = "http://www.dzkbw.com/books/%s/%s/%s/001.htm" % (v, SUBJ[subj], b)
        try:
            h = fetch(url)
            chs = chapters(h)
            if chs:
                data[key] = chs
                print("[%d/%d] %-28s %d 章 %s" % (i, len(jobs), key, len(chs),
                      " / ".join(c["title"] for c in chs[:3])), flush=True)
            else:
                print("[%d/%d] %-28s 无章信息" % (i, len(jobs), key), flush=True)
        except Exception as e:
            print("[%d/%d] %-28s 跳过 %s" % (i, len(jobs), key, e), flush=True)
        time.sleep(1.2)
        if i % 10 == 0:
            json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("完成，共 %d 个册次 → %s" % (len(data), OUT))


if __name__ == "__main__":
    main()

