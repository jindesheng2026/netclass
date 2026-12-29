# -*- coding: utf-8 -*-
"""d507 换行塌陷族 sem4（#1885929 型）：数学函数/解析式语境收紧。只读 dry，导出 CSV 抽样。"""
import sqlite3, os, re, collections, csv

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(u"[\s\u3000．。；;：:、，,？?！!（）()＿_＿\-—＝=·★☆□○△◇\"'‘’“”]")
HAN = re.compile(u"[\u4e00-\u9fff]")
OPT_LABEL = re.compile(u"^[A-D]\s*[、.．:：]")
ROLE = re.compile(u"^[A-ZＳ]\s*[:：]")
STEP = re.compile(u"^[a-z]\s*[、.．]")           # 步骤标号 a、b、
FILL = re.compile(u"^[a-z]\s*[=＝]")            # 填空标号 a＝
MIX_OPT = re.compile(u"[A-D]\s*[．.]")
VAR1 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω]$")
VAR2 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω][0-9]?$")
NUM_ONLY = re.compile(u"^[0-9.]+$")
COORD_PAREN = re.compile(u"[（(）),，-]")
PHY = set(u"vpsFrhρkdtmgωθμσλδρ")            # 物理量/元件标注（复用 exp_flat）
BREAK = re.compile(u"(不论|已知|若|当|则|求|的|与|和|在|轴|值|为|上|中|范围|图象|图像|坐标|定点|公共点|增大|减小|相交|经过|平移|半径|直径|解析式|单调|取值)")
ALG_CTX = re.compile(u"(函数|解析式|反比例|正比例|一次函数|二次函数|方程|代数式|抛物线|双曲线|不等式|待定系数|因式)")
SEQ_CTX = re.compile(u"(数列|等比|等差|\{[a-z])")
SUBJ_OK = (u"数学", u"物理", u"化学", u"科学")


def clean(s):
    return PUNCT.sub("", IMG.sub("", s or ""))


def analyze(stem):
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 3:
        return None
    bare = sum(1 for x in lines if clean(x) and NUM_ONLY.match(clean(x)) and not COORD_PAREN.search(x))
    if bare >= 3:
        return ("EX_TABLE", None)
    if len(MIX_OPT.findall(stem)) >= 2:
        return ("EX_MIXOPT", None)
    if SEQ_CTX.search(stem):
        return ("EX_SEQ", None)
    han = len(HAN.findall(stem))
    if han >= 180:
        return ("EX_LONG", None)
    imgs = len(IMG.findall(stem))
    var_frags = []; coord = 0
    for i, ln in enumerate(lines):
        c = clean(ln)
        if not c:
            continue
        if OPT_LABEL.match(ln) or ROLE.match(ln) or STEP.match(ln) or FILL.match(ln):
            continue
        if VAR1.match(c) or (VAR2.match(c) and len(c) <= 2):
            # 图注残留：上下 1 行内是 IMG 行
            near_img = any(IMG.search(x) for x in lines[max(0, i - 1):i] + lines[i + 1:i + 2])
            var_frags.append((i, c, near_img))
        elif re.search(u"[0-9()（）]", c) and len(c) <= 4:
            coord += 1
    if len(var_frags) < 2:
        return None
    # 代数语境：数学题需含函数/解析式语境；理化需 ALG_CTX 强语境
    subj_is_math = u"数学" in (SUBJ_OK and "")
    alg = bool(ALG_CTX.search(stem))
    broken = 0; real_var = []
    for i, c, near_img in var_frags:
        if near_img:
            continue
        if c in PHY:
            continue
        win = " ".join(lines[max(0, i - 2):i] + lines[i + 1:i + 3])
        if len(HAN.findall(win)) >= 2 and BREAK.search(win):
            broken += 1; real_var.append(c)
    if broken < 2 or len(real_var) < 2:
        return None
    if not alg:
        return ("EX_NOALG", None)
    return (None, {"lines": len(lines), "var": len(real_var), "coord": coord,
                   "broken": broken, "han": han, "imgs": imgs})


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
    A.append(rec)

print("扫描", n, "| A 强", len(A), "| 噪声", dict(noise))
os.makedirs(os.path.join(ROOT, "data", "export"), exist_ok=True)
with open(os.path.join(ROOT, "data", "export", "d507_lb_sem4_A.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["id", "qtype", "lines", "var", "coord", "broken", "han", "imgs", "stem"])
    w.writerows(A)
for x in A[:30]:
    print("  ", x[0], x[1], "行", x[2], "var", x[3], "打", x[5], "汉", x[6], "图", x[7], "|", x[8][:72])
d = con.execute("SELECT stem FROM questions WHERE id=?", (1885929,)).fetchone()
if d:
    print("1885929:", analyze(d["stem"]))
con.close()
