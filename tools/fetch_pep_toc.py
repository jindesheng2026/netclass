# -*- coding: utf-8 -*-
"""从国家中小学智慧教育平台(tch_material)抓初中数学/物理/化学电子教材的目录页，
生成 data/textbook_toc.json（键：版本|学科|年级册 → [{ch,title}]）

用法：
  python tools/fetch_pep_toc.py --list      只列候选教材
  python tools/fetch_pep_toc.py --run       下载并解析
"""
import argparse, json, os, re, sys, time

import requests
from fitz import open as pdfopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "_toc_parts")
PDFDIR = os.path.join(ROOT, "data", "_toc_pdf")
OUT = os.path.join(ROOT, "data", "textbook_toc.json")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/122.0 Safari/537.36"}

SUBJ = {"数学": "shuxue", "物理": "wuli", "化学": "huaxue"}
GRADES = {"七年级": "7", "八年级": "8", "九年级": "9"}
VER_KEEP = ("人教版", "北师大版", "苏教版", "鲁教版", "冀教版", "沪教版",
            "沪科版", "苏科版", "北京版", "湘教版", "华东师大版", "浙教版", "青岛版", "科粤版", "教科版")


def part_urls():
    u = "https://s-file-1.ykt.cbern.com.cn/zxx/ndrs/resources/tch_material/version/data_version.json"
    d = requests.get(u, headers=UA, timeout=25).json()
    return d["urls"].split(",")


def all_items():
    os.makedirs(CACHE, exist_ok=True)
    items = []
    for u in part_urls():
        fn = os.path.join(CACHE, os.path.basename(u))
        if os.path.exists(fn) and os.path.getsize(fn) > 1000:
            arr = json.load(open(fn, encoding="utf-8"))
        else:
            arr = requests.get(u, headers=UA, timeout=60).json()
            json.dump(arr, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
        items += arr
    return items


def tags(it):
    return [t["tag_name"] for t in it.get("tag_list", [])]


def pick(items):
    """筛出 初中 数学/物理/化学 教材，返回 [(key, url, title)]"""
    res = {}
    for it in items:
        title = (it.get("global_title") or {}).get("zh-CN", "")
        tg = tags(it)
        if "电子教材" not in tg:
            continue
        if not re.search(r"义务教育教科书", title):
            continue
        subj = next((s for s in SUBJ if s in title), None)
        if not subj:
            continue
        if not any(g in title for g in GRADES):
            continue
        if "初中" not in tg and not any(g in tg for g in GRADES):
            continue
        ver = next((v for v in VER_KEEP if v in tg), None)
        if not ver:
            continue
        term = "上" if "上册" in title or "上册" in tg else ("下" if "下册" in title or "下册" in tg else "?")
        grade = next((g for g in GRADES if g in title or g in tg), "")
        if term == "?" or not grade:
            continue
        pdf = None
        for ti in it.get("ti_items", []):
            if ti.get("ti_format") == "pdf" and ti.get("ti_storages"):
                pdf = ti["ti_storages"][0]
                break
        if not pdf:
            continue
        key = "%s|%s|%s%s" % (ver, subj, GRADES[grade], "s" if term == "上" else "x")
        res.setdefault(key, (pdf, title, it["id"]))
    return res


def toc_from_pdf(path):
    """取前 10 页找"目录"，抽取 第N章 标题"""
    doc = pdfopen(path)
    best = []
    try:
        for i in range(min(12, doc.page_count)):
            txt = doc[i].get_text("text") or ""
            if "目录" not in txt and "目 录" not in txt:
                continue
            txt = txt.replace("目 录", "目录").replace(" ", "")
            chs = []
            for m in re.finditer(r"第([一二三四五六七八九十]+)章([^\n第]{1,40})", txt):
                chs.append((m.group(1), m.group(2)))
            if len(chs) > len(best):
                best = chs
        return best
    finally:
        doc.close()


CN = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}


def cn2int(s):
    if s == "十":
        return 10
    if "十" in s:
        a, _, b = s.partition("十")
        return (CN.get(a, 1) if a else 1) * 10 + (CN.get(b, 0) if b else 0)
    v = 0
    for ch in s:
        v = v * 10 + CN.get(ch, 0)
    return v


def clean(name):
    name = re.sub(r"[\s　]+", "", name)
    name = re.sub(r"[\.…·]+$", "", name)
    name = re.sub(r"^\d+$", "", name)
    return name.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args()

    items = all_items()
    cand = pick(items)
    print("候选教材 %d 本" % len(cand))
    keys = sorted(cand)
    by_subj = {}
    for k in keys:
        by_subj.setdefault(k.split("|")[1], []).append(k)
    for s, ks in by_subj.items():
        print("  %s: %d 本  %s" % (s, len(ks), " / ".join(ks[:6])))
    if a.list:
        for k in keys:
            print(" ", k, "→", cand[k][1])
        return

    if not a.run:
        return
    os.makedirs(PDFDIR, exist_ok=True)
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT, encoding="utf-8"))
    for i, k in enumerate(keys, 1):
        if data.get(k):
            continue
        pdf, title, rid = cand[k]
        fn = os.path.join(PDFDIR, rid + ".pdf")
        try:
            if not os.path.exists(fn) or os.path.getsize(fn) < 10000:
                with requests.get(pdf, headers=UA, timeout=300, stream=True) as r:
                    r.raise_for_status()
                    with open(fn, "wb") as f:
                        for chunk in r.iter_content(1 << 20):
                            f.write(chunk)
            chs = toc_from_pdf(fn)
            out = []
            seen = set()
            for cn, nm in chs:
                c = cn2int(cn)
                nm = clean(nm)
                if not c or not nm or c in seen or len(nm) < 2:
                    continue
                seen.add(c)
                out.append({"ch": c, "title": "第%d章 %s" % (c, nm)})
            if out:
                data[k] = out
                print("[%d/%d] %-22s %d章 %s" % (i, len(keys), k, len(out),
                      " / ".join(x["title"] for x in out[:4])), flush=True)
            else:
                print("[%d/%d] %-22s 未取到目录" % (i, len(keys), k), flush=True)
        except Exception as e:
            print("[%d/%d] %-22s 失败 %s" % (i, len(keys), k, e), flush=True)
        finally:
            if os.path.exists(fn):
                try:
                    os.remove(fn)
                except Exception:
                    pass
        json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        time.sleep(1)
    print("完成 %d 册 → %s" % (len(data), OUT))


if __name__ == "__main__":
    main()
