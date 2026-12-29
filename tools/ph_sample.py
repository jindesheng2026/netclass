# -*- coding: utf-8 -*-
"""初中物理资料盘点：抽样看文本量 / 版本 / 城市 / 题量 / 有无答案。

只读不写库。样本按六个物理目录分层抽取，每层 10 份。
"""
import os, re, sys, json, random, collections
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit, parser

ROOT = r"E:\BaiduNetdiskDownload\初中整理266"
DIRS = [
    ("八上", r"八年级\八年级上册\八上物理"),
    ("八下", r"八年级\八年级下册\八下物理"),
    ("九上", r"九年级\九年级上册(1)\九上物理"),
    ("九下", r"九年级\九年级下册(1)\九下物理"),
    ("中考专项1", r"中考专项\物理中考专项"),
    ("中考专项2", r"九年级\中考专项\物理中考专项"),
]
VER = [
    ("人教版", r"人教|人民教育"),
    ("苏科版", r"苏科|江苏科学技术"),
    ("沪科版", r"沪科(?!粤)|上海科学技术"),
    ("沪粤版", r"沪粤|粤沪|广东教育|上海科技.*广东"),
    ("北师大版", r"北师|北京师范"),
    ("教科版", r"教科版|教育科学"),
    ("沪教版", r"沪教"),
    ("鲁教版", r"鲁教|山东教育"),
    ("浙教版", r"浙教|浙江教育"),
]
PROV = ["北京","上海","天津","重庆","河北","山西","辽宁","吉林","黑龙江","江苏","浙江","安徽","福建",
        "江西","山东","河南","湖北","湖南","广东","广西","海南","四川","贵州","云南","陕西","甘肃",
        "青海","宁夏","新疆","内蒙古","西藏","深圳","广州","长沙","武汉","成都","南京","杭州","苏州",
        "郑州","合肥","福州","厦门","济南","青岛","沈阳","大连","哈尔滨","长春","石家庄","太原","南昌",
        "南宁","昆明","贵阳","兰州","西宁","银川","乌鲁木齐","呼和浩特","海口"]
MEDIA = r"E:\jin\netclass\data\_ph_tmp"


def grab(path, tag):
    d = os.path.join(MEDIA, tag)
    os.makedirs(d, exist_ok=True)
    try:
        lines, imgs = textkit.extract_text_lines(path, d, "x", subsup=True)
    except Exception as e:
        return "", [], "抽取失败:%s" % e
    txt = "\n".join(x if isinstance(x, str) else str(x) for x in lines)
    return txt, imgs, ""


def main(n=10):
    random.seed(3)
    rows = []
    for tag, rel in DIRS:
        p = os.path.join(ROOT, rel)
        fs = [os.path.join(dp, f) for dp, _, ff in os.walk(p) for f in ff
              if f.lower().endswith((".pdf", ".docx", ".doc"))]
        pick = random.sample(fs, min(n, len(fs)))
        for fp in pick:
            txt, imgs, err = grab(fp, tag)
            tl = len(txt)
            head = txt[:600]
            vers = [k for k, pat in VER if re.search(pat, head) or re.search(pat, os.path.basename(fp))]
            city = [c for c in PROV if c in os.path.basename(fp) or c in head[:300]]
            qs = parser.parse_lines(txt.split("\n"), "", "物理") if tl > 150 else []
            nans = sum(1 for q in (qs or []) if (q.get("answer") or "").strip())
            rows.append(dict(tag=tag, name=os.path.basename(fp)[:52], len=tl,
                             ver=",".join(vers[:2]), city=",".join(city[:2]),
                             nq=len(qs or []), nans=nans, imgs=len(imgs), err=err))
    print("%-10s %-52s %6s %-10s %-8s %4s %4s %4s" % ("层", "文件名", "字数", "版本", "城市", "题", "答", "图"))
    for r in rows:
        print("%-10s %-52s %6d %-10s %-8s %4d %4d %4d %s" % (
            r["tag"], r["name"], r["len"], r["ver"] or "-", r["city"] or "-", r["nq"], r["nans"], r["imgs"], r["err"]))
    st = collections.Counter()
    for r in rows:
        st["扫描或空(%d字以下)" % 150 if r["len"] < 150 else "有文本"] += 1
        st["有答案" if r["nans"] > 0 else "无答案"] += 1
        st["版本已识别" if r["ver"] else "版本未识别"] += 1
        st["城市已识别" if r["city"] else "城市未识别"] += 1
    print("\n汇总：", dict(st))
    json.dump(rows, open(r"E:\jin\netclass\data\_ph_sample.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
