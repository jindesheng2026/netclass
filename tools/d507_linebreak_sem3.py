# -*- coding: utf-8 -*-
"""d507 换行塌陷族 sem3（#1885929 型）：修表格误伤，导出 A/B CSV 抽样判干净率。只读 dry。"""
import sqlite3, os, re, collections, csv

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(u"[\s\u3000．。；;：:、，,？?！!（）()＿_＿\-—＝=·★☆□○△◇\"'‘’“”]")
HAN = re.compile(u"[\u4e00-\u9fff]")
OPT_LABEL = re.compile(u"^[A-D]\s*[、.．:：]")
ROLE = re.compile(u"^[A-ZＳ]\s*[:：]")
MIX_OPT = re.compile(u"[A-D]\s*[．.]")
VAR1 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω]$")
VAR2 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω][0-9]?$")
NUM_ONLY = re.compile(u"^[0-9.]+$")
COORD_PAREN = re.compile(u"[（(）),，-]")
BREAK = re.compile(u"(不论|已知|若|当|则|求|的|与|和|在|轴|值|为|上|中|范围|图象|图像|函数|坐标|定点|公共点|增大|减小|取值|相交|经过|平移|半径|直径|解析式|单调|取值范围)")
SUBJ_OK = (u"数学", u"物理", u"化学", u"科学")


def clean(s):
    return PUNCT.sub("", IMG.sub("", s or ""))


def analyze(stem):
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 3:
        return None
    # 表格裸数字列：原始行不含括号/逗号、clean 后裸数字 ≥3 → 统计表
    bare = 0
    for x in lines:
        c = clean(x)
        if c and NUM_ONLY.match(c) and not COORD_PAREN.search(x):
            bare += 1
    if bare >= 3:
        return ("EX_TABLE", None)
    if len(MIX_OPT.findall(stem)) >= 2:
        return ("EX_MIXOPT", None)
    var_frags = []; coord = 0
    for i, ln in enumerate(lines):
        c = clean(ln)
        if not c:
            continue
        if OPT_LABEL.match(ln) or ROLE.match(ln):
            continue
        if VAR1.match(c) or (VAR2.match(c) and len(c) <= 2):
            var_frags.append((i, c))
        elif re.search(u"[0-9()（）]", c) and len(c) <= 4:
            coord += 1
    if len(var_frags) < 2:
        return None
    broken = 0
    for i, c in var_frags:
        win = " ".join(lines[max(0, i - 2):i] + lines[i + 1:i + 3])
        if len(HAN.findall(win)) >= 2 and BREAK.search(win):
            broken += 1
    if broken < 2:
        return None
    return (None, {"lines": len(lines), "var": len(var_frags), "coord": coord,
                   "broken": broken, "han": len(HAN.findall(stem)),
                   "imgs": len(IMG.findall(stem))})


con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
A, B, noise = [], [], collections.Counter()
n = 0
for r in con.execute("SELECT q.id,q.resource_id,q.seq,q.qtype,r.subject,q.stem FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"):
    subj = r["subject"] or ""; stem = r["stem"] or ""; n += 1
    if not any(k in subj for k in SUBJ_OK):
        continue
    res = analyze(stem)
    if not res:
        continue
    ex, a = res
    if ex:
        noise[ex] += 1; continue
    if a["han"] < 12:
        noise["纯碎片短题干"] += 1; continue
    rec = (r["id"], r["qtype"], a["lines"], a["var"], a["coord"], a["broken"], a["han"], a["imgs"],
           stem.replace("\n", " / "))
    if a["broken"] >= 2 and a["var"] >= 2:
        A.append(rec)
    else:
        B.append(rec)

print("扫描", n, "| A 强", len(A), "| B 边界", len(B), "| 噪声", dict(noise))
os.makedirs(os.path.join(ROOT, "data", "export"), exist_ok=True)
with open(os.path.join(ROOT, "data", "export", "d507_lb_sem3_A.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["id", "qtype", "lines", "var", "coord", "broken", "han", "imgs", "stem"])
    w.writerows(A)
with open(os.path.join(ROOT, "data", "export", "d507_lb_sem3_B.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["id", "qtype", "lines", "var", "coord", "broken", "han", "imgs", "stem"])
    w.writerows(B)

d = con.execute("SELECT stem FROM questions WHERE id=?", (1885929,)).fetchone()
if d:
    print("1885929:", analyze(d["stem"]))
con.close()
