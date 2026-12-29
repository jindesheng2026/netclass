# -*- coding: utf-8 -*-
"""初中数学资料全量扫描：识别年级/册次、教材版本、城市、类别，做质量门。

只读不写库；结果写 data/math_scan.jsonl（每份一行）。
用法：
  python tools/math_scan.py --limit 100
  python tools/math_scan.py            # 全量
  python tools/math_scan.py --restart  # 忽略断点
断点：data/math_scan_done.txt（按路径追加）

教材版本按「源目录名」判定（文件名里几乎不带版本）；目录形态有
「北师（数学）」「人教版（数学）」「沪教54（数学）」「北师大版」「沪教（五四制）」等，
统一用覆盖全路径的正则匹配，五四制/上海试用本优先于通用简称。
"""
import os, re, sys, json, time, hashlib

ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT); os.chdir(ROOT)
import textkit, parser

SRC = r"E:\BaiduNetdiskDownload\初中整理266"
OUT = os.path.join(ROOT, "data", "math_scan.jsonl")
DONE = os.path.join(ROOT, "data", "math_scan_done.txt")

# 数学目录 → (年级, 册次)
SCOPE = [
    ("七年级", "上册", r"七年级\七年级上册\新七上数学"),
    ("七年级", "下册", r"七年级\七年级下册\七下数学"),
    ("八年级", "上册", r"八年级\八年级上册\八上数学"),
    ("八年级", "下册", r"八年级\八年级下册\八下数学"),
    ("九年级", "上册", r"九年级\九年级上册(1)\九上数学"),
    ("九年级", "下册", r"九年级\九年级下册(1)\九下数学"),
    ("九年级", "中考", r"九年级\中考专项\数学中考专项"),
]

# 顺序即优先级：特殊版本在前，通用简称在后
VER = [
    ("沪教版（五四制）", r"沪教\s*5?4|沪教（五四制）|沪教\(五四制\)|上海\s*5?4|上海[^\\/]{0,6}五四|五四制.*沪教"),
    ("沪教版", r"沪教（上海试用本）|沪教\s*版|沪教（数学）|沪教\(数学\)|上海试用本|沪教版"),
    ("北师大版", r"北师大|北师（数学）|北师\(数学\)|北师版"),
    ("北京版", r"北京版|北京（数学）|北京\(数学\)"),
    ("沪科版", r"沪科"),
    ("苏科版", r"苏科"),
    ("浙教版", r"浙教"),
    ("湘教版", r"湘教"),
    ("青岛版", r"青岛"),
    ("冀少版", r"冀少"),
    ("冀教版", r"冀教|翼教"),
    ("鲁教版（五四制）", r"鲁教"),
    ("华师大版", r"华师"),
    ("人教版", r"人教版|人教（数学）|人教\(数学\)|人教"),
]
# 卷面版本声明（少数试卷封面会写）
VER_DECL = re.compile(r"(沪教|北师大|北京|沪科|苏科|浙教|湘教|青岛|冀教|鲁教|华师|人教)[版]?[^。，,\n]{0,6}(数学|七年级|八年级|九年级|上册|下册)")
VER_MAP = {"沪教": "沪教版", "北师大": "北师大版", "北京": "北京版", "沪科": "沪科版",
           "苏科": "苏科版", "浙教": "浙教版", "湘教": "湘教版", "青岛": "青岛版",
           "冀教": "冀教版", "鲁教": "鲁教版", "华师": "华师大版", "人教": "人教版"}

CITY = ["北京","上海","天津","重庆","河北","山西","辽宁","吉林","黑龙江","江苏","浙江","安徽","福建",
        "江西","山东","河南","湖北","湖南","广东","广西","海南","四川","贵州","云南","陕西","甘肃",
        "青海","宁夏","新疆","内蒙古","西藏","深圳","广州","珠海","佛山","东莞","中山","惠州","江门",
        "汕头","湛江","肇庆","长沙","株洲","衡阳","岳阳","武汉","宜昌","襄阳","成都","绵阳","南充",
        "南京","苏州","无锡","常州","南通","徐州","扬州","盐城","杭州","宁波","温州","嘉兴","金华",
        "台州","绍兴","郑州","洛阳","南阳","济南","青岛","潍坊","烟台","临沂","淄博","合肥","芜湖",
        "蚌埠","福州","厦门","泉州","漳州","石家庄","唐山","保定","邯郸","沈阳","大连","鞍山","西安",
        "咸阳","宝鸡","南昌","赣州","九江","南宁","柳州","桂林","昆明","曲靖","贵阳","遵义","太原",
        "大同","哈尔滨","大庆","长春","吉林市","呼和浩特","包头","兰州","天水","海口","三亚","乌鲁木齐",
        "银川","西宁"]
CITY_RE = re.compile("|".join(sorted(CITY, key=len, reverse=True)))
CITY_DECL = re.compile(r"([\u4e00-\u9fff]{2,4}?)(?:市|省|自治区)")

CAT = [
    ("答题卡", r"答题卡|答案卷|纯答案"),
    ("教辅整书", r"必刷题|一遍过|五三|教材全解|整书|全册|同步练习册|电子教材"),
    ("讲义", r"讲义|学案|教案|知识清单|知识梳理|知识点|思维导图|复习提纲|背记|归纳|清单|总结|每日一练|早背晚默|小纸条"),
    ("模拟卷", r"模拟|一模|二模|三模|联考|适应性|调研|质检|诊断"),
    ("统考真题", r"中考|学业水平|期末|期中|真题|统考|会考"),
    ("专项训练", r"专题|专项|题型|易错|压轴|微专题|专享"),
    ("单元测试", r"单元|章末|章节|测试|分层练习|同步练习|课后作业|每日一练|月考|周练|课时"),
]
PAPER = re.compile(r"[（(]([\u4e00-\u9fff]{2,10}卷)[）)]")
BAD_NAME = re.compile(r"答题卡|答案卷|纯答案")


def klass(rel, name):
    for k, pat in CAT:
        if re.search(pat, name):
            return k
    if PAPER.search(name):
        return "统考真题"
    j = rel.replace("\\", "/") + "/" + name
    for k, pat in CAT:
        if re.search(pat, j):
            return k
    return "其他"


def version_of(rel, head=""):
    """版本只看目录（rel 去掉文件名），避免把「（北京卷）」这类城市写法误判成北京版。"""
    p = os.path.dirname(rel.replace("/", "\\"))
    for k, pat in VER:
        if re.search(pat, p):
            return k, "目录"
    m = VER_DECL.search(head)
    if m:
        v = VER_MAP.get(m.group(1), "")
        if v:
            return v, "卷面"
    if "通用" in p:
        return "通用", "目录"
    return "", ""


def grab(path):
    """只取文本，不落图（落图会写出百万级临时文件把盘吃满）"""
    try:
        lines, imgs = textkit.extract_text_lines(path, None, "x", subsup=True)
    except Exception as e:
        return "", 0, "抽取失败:%s" % str(e)[:60]
    txt = "\n".join(x if isinstance(x, str) else str(x) for x in lines)
    return txt, len(imgs), ""


def analyze(rel, grade, term, path):
    name = os.path.basename(path)
    txt, nimgs, err = grab(path)
    tl = len(txt)
    head = txt[:1500]
    qs = parser.parse_lines(txt.split("\n"), "", "数学") if tl >= 150 else []
    nq = len(qs or [])
    nans = sum(1 for q in (qs or []) if (q.get("answer") or "").strip())
    ver, ver_src = version_of(rel, head)
    city, city_src = "", ""
    m = CITY_RE.search(name)
    if m:
        city, city_src = m.group(0), "文件名"
    else:
        m = CITY_DECL.search(head[:400])
        if m and m.group(1) in CITY:
            city, city_src = m.group(1), "卷面"
    cat = klass(rel, name)
    gate, gmsg = "ok", ""
    if err:
        gate, gmsg = "failed", err
    elif tl < 150:
        gate, gmsg = "scanned", "文字层 %d 字，疑似扫描件/纯图" % tl
    elif nq == 0:
        gate, gmsg = "noquestion", "切不出题（%d 字）" % tl
    elif nans == 0:
        gate, gmsg = "noanswer", "题 %d 道，无一道带答案" % nq
    elif BAD_NAME.search(name):
        gate, gmsg = "skip", "答题卡/纯答案"
    return dict(rel=rel, name=name, grade=grade, term=term, tl=tl, nq=nq, nans=nans, imgs=nimgs,
                ver=ver, ver_src=ver_src, city=city, city_src=city_src, cat=cat,
                gate=gate, msg=gmsg)


def main():
    limit = 0
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    done = set()
    if "--restart" not in sys.argv and os.path.exists(DONE):
        done = set(x.strip() for x in open(DONE, encoding="utf-8") if x.strip())
    todo = []
    for grade, term, rel in SCOPE:
        base = os.path.join(SRC, rel)
        for dp, _, fs in os.walk(base):
            for f in fs:
                if not f.lower().endswith((".pdf", ".docx", ".doc")):
                    continue
                p = os.path.join(dp, f)
                if p in done:
                    continue
                todo.append((os.path.relpath(p, SRC), grade, term, p))
    todo.sort()
    if limit:
        todo = todo[:limit]
    print("待扫 %d 份（已完成 %d）" % (len(todo), len(done)), flush=True)
    t0 = time.time()
    with open(OUT, "a", encoding="utf-8") as fo, open(DONE, "a", encoding="utf-8") as fd:
        for i, (rel, g, t, p) in enumerate(todo, 1):
            try:
                r = analyze(rel, g, t, p)
            except Exception as e:
                r = dict(rel=rel, name=os.path.basename(p), grade=g, term=t, tl=0, nq=0, nans=0,
                         imgs=0, ver="", ver_src="", city="", city_src="", cat="其他",
                         gate="failed", msg="异常:%s" % str(e)[:60])
            fo.write(json.dumps(r, ensure_ascii=False) + "\n"); fo.flush()
            fd.write(p + "\n"); fd.flush()
            if i % 20 == 0:
                print("  %d/%d  %.1fs/份  %s" % (i, len(todo), (time.time() - t0) / i, r["name"][:40]), flush=True)
    print("完成 %d 份，%.0f 秒" % (len(todo), time.time() - t0))


if __name__ == "__main__":
    main()
