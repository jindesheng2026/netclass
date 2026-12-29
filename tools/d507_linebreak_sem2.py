# -*- coding: utf-8 -*-
"""d507 换行塌陷族 sem2（#1885929 型）收紧分层（只读 dry）。
主信号：孤立小写变量字母独立行，夹在被打断的中文句之间。
排除：表格数字列、选项标签/选项混排、下标族（纯数字/配对下标归 exp_flat）、点标注、材料软换行。
"""
import sqlite3, os, re, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(u"[\s\u3000．。；;：:、，,？?！!（）()＿_＿\-—＝=·★☆□○△◇\"'‘’“”]")
HAN = re.compile(u"[\u4e00-\u9fff]")
OPT_LABEL = re.compile(u"^[A-D]\s*[、.．:：]")
ROLE = re.compile(u"^[A-ZＳ]\s*[:：]")
MIX_OPT = re.compile(u"[A-D]\s*[．.]")
VAR1 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω]$")
VAR2 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω][0-9]?$")
FRAG_COORD = re.compile(u"^[（(]?[0-9.、,)+-−/×÷·]*[（()）]")
NUM_ONLY = re.compile(u"^[0-9.、,)+-−/×÷·]*$")
# 句内打断槽词（变量本应嵌在这里）
BREAK = re.compile(u"(不论|已知|若|当|则|求|的|与|和|在|轴|值|为|上|中|范围|图象|图像|函数|坐标|定点|公共点|增大|减小|取值|相交|经过|平移|半径|直径|解析式)")
SUBJ_OK = (u"数学", u"物理", u"化学", u"科学")


def clean(s):
    return PUNCT.sub("", IMG.sub("", s or ""))


def analyze(stem):
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 3:
        return None
    # 表格数字列：纯数字/小数独立行 ≥3 → 统计表，排除
    num_lines = sum(1 for x in lines if clean(x) and NUM_ONLY.match(clean(x)) and re.search(u"[0-9]", clean(x)))
    if num_lines >= 3:
        return ("EX_TABLE", None)
    # 选项混排：行内 A./B./C./D. ≥2 处 → 选项没切进 options，另族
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
        elif FRAG_COORD.match(c) and len(c) <= 4:
            coord += 1
    # 至少 2 个孤立变量字母行
    if len(var_frags) < 2:
        return None
    # 上下文窗口：碎片上下各 2 行内有中文打断句
    broken = 0
    for i, c in var_frags:
        win = " ".join(lines[max(0, i - 2):i] + lines[i + 1:i + 3])
        if len(HAN.findall(win)) >= 2 and BREAK.search(win):
            broken += 1
    if broken < 2:
        return None
    return (None, {"lines": len(lines), "var": len(var_frags), "coord": coord,
                   "broken": broken, "han": len(HAN.findall(stem))})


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
    if a["broken"] >= 2 and a["var"] >= 2:
        A.append((r["id"], r["qtype"], a["lines"], a["var"], a["coord"], a["broken"],
                  stem[:80].replace("\n", " / ")))
    else:
        B.append((r["id"], r["qtype"], a["lines"], a["var"], a["coord"], a["broken"],
                  stem[:80].replace("\n", " / ")))

print("扫描", n, "| A 强", len(A), "| B 边界", len(B), "| 噪声", dict(noise))
print("=== A 样例 30 ===")
for x in A[:30]:
    print("  ", x[0], x[1], "行", x[2], "var", x[3], "coord", x[4], "打断", x[5], "|", x[6])
print("=== B 样例 15 ===")
for x in B[:15]:
    print("  ", x[0], x[1], "行", x[2], "var", x[3], "打断", x[5], "|", x[6])

d = con.execute("SELECT stem FROM questions WHERE id=?", (1885929,)).fetchone()
if d:
    print("1885929:", analyze(d["stem"]))
con.close()
