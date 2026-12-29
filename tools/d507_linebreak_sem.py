# -*- coding: utf-8 -*-
"""d507 换行塌陷族（#1885929 型）语义分层扫描（只读 dry）。
真塌陷：理科综合题，变量/坐标碎片被甩成独立短行，夹在被打断的中文句之间。
排除：选项标签行、对话角色、点标注、答案字母串、材料软换行、经纬度标注。
分层：A 强（两侧中文打断 + ≥2 碎片）/ B 边界（单侧或弱信号）；输出样例与干净率抽样。
"""
import sqlite3, os, re, collections, csv

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
IMG = re.compile(r"【IMG:[^】]*】")
PUNCT = re.compile(u"[\s\u3000．。；;：:、，,？?！!（）()＿_＿\-—＝=·★☆□○△◇\"'‘’“”]")
HAN = re.compile(u"[\u4e00-\u9fff]")
# 选项标签 / 对话角色（大写字母打头）
OPT_LABEL = re.compile(u"^[A-D]\s*[、.．:：]")
ROLE = re.compile(u"^[A-ZＳＳＤ]\s*[:：]")
# 单变量字母（小写拉丁 + 希腊）
VAR1 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω]$")
VAR2 = re.compile(u"^[a-zαβγδεζηθικλμνξοπρστυφχψω][0-9]?$")
# 坐标/括号碎片：仅括号、数字、运算符、逗号、点
FRAG = re.compile(u"^[（(]?[0-9.、,)+-−/×÷·]*$")
# 中文行末尾/句内的打断槽信号（变量本应嵌在这里）
BREAK = re.compile(u"(不论|已知|若|当|则|求|的|与|和|在|轴|值|为|上|中|范围|图象|图像|函数|坐标|定点|公共点|增大|减小|取值|范围中)$")

SUBJ_OK = (u"数学", u"物理", u"化学", u"科学")


def clean(s):
    return PUNCT.sub("", IMG.sub("", s or ""))


def classify(line):
    """返回 None（非碎片）/ 'VAR' / 'FRAG' / 排除原因。"""
    c = clean(line)
    if not c:
        return None
    if OPT_LABEL.match(line) or ROLE.match(line):
        return "EX_LABEL"
    if VAR1.match(c):
        return "VAR"
    if VAR2.match(c) and len(c) <= 2:
        return "VAR"
    if FRAG.match(c) and 0 < len(c) <= 4 and re.search(u"[0-9()（）]", c):
        return "FRAG"
    return None


def analyze(stem):
    lines = [x for x in stem.split("\n") if x.strip()]
    if len(lines) < 3:
        return None
    frags = []
    ex_label = 0
    for i, ln in enumerate(lines):
        k = classify(ln)
        if k == "EX_LABEL":
            ex_label += 1
        elif k in ("VAR", "FRAG"):
            frags.append((i, k, clean(ln)))
    if len(frags) < 2:
        return None
    # 软换行护栏：中文行平均长度 ≥6 视为正常折行材料
    han_lines = [x for x in lines if len(HAN.findall(x)) >= 2]
    if han_lines and sum(len(clean(x)) for x in han_lines) / len(han_lines) >= 6:
        # 中文行都很长（材料软换行）；塌陷题中文行常被打断成短槽
        pass
    # 上下文：碎片相邻（上/下）是否中文打断行
    broken = 0
    for i, k, c in frags:
        ctx = ""
        if i > 0:
            ctx += lines[i - 1]
        if i < len(lines) - 1:
            ctx += lines[i + 1]
        if len(HAN.findall(ctx)) >= 2 and (BREAK.search(lines[i - 1]) if i > 0 else False):
            broken += 1
    total_han = len(HAN.findall(stem))
    return {"lines": len(lines), "frags": frags, "broken": broken,
            "ex_label": ex_label, "han": total_han, "han_lines": len(han_lines)}


con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
A, B, noise = [], [], collections.Counter()
n = 0
for r in con.execute("SELECT q.id,q.resource_id,q.seq,q.qtype,r.subject,q.stem FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"):
    subj = r["subject"] or ""
    stem = r["stem"] or ""
    n += 1
    if not any(k in subj for k in SUBJ_OK):
        continue
    a = analyze(stem)
    if not a:
        continue
    if a["han"] < 12:
        noise["纯碎片短题干"] += 1; continue
    if a["broken"] >= 2 and len(a["frags"]) >= 2:
        A.append((r["id"], r["qtype"], a["lines"], len(a["frags"]), a["broken"],
                  stem[:80].replace("\n", " / ")))
    elif a["broken"] >= 1:
        B.append((r["id"], r["qtype"], a["lines"], len(a["frags"]), a["broken"],
                  stem[:80].replace("\n", " / ")))
    else:
        noise["无打断语境"] += 1

print("扫描", n, "| A 强", len(A), "| B 边界", len(B), "| 噪声", dict(noise))
print("=== A 样例 30 ===")
for x in A[:30]:
    print("  ", x[0], x[1], "行", x[2], "碎片", x[3], "打断", x[4], "|", x[5])
print("=== B 样例 15 ===")
for x in B[:15]:
    print("  ", x[0], x[1], "行", x[2], "碎片", x[3], "打断", x[4], "|", x[5])

# 代表题
d = con.execute("SELECT stem FROM questions WHERE id=?", (1885929,)).fetchone()
if d:
    print("1885929 分析:", analyze(d["stem"]))
con.close()
