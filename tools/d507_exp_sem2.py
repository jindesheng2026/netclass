# -*- coding: utf-8 -*-
"""指数平铺 前后语义分层 v2（只读 dry）。
预处理剥掉【IMG:文件名】后逐 token 分类：
  A 数学幂次强信号：两侧代数 + 平方/立方/面积/体积/乘方/多项式/函数等语境
  B 数学代数式弱候选：两侧代数，无幂次语境词
  C 物理量编号下标：物理 + 物理量字母集
  D 样本/并列下标：后接顿号逗号，或同字母 1/2 配对
  E 单位/系数/其他
输出分层题数、token 数，A/B 抽样 CSV 供干净率核验。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

MS = qa._MS_POW; SCR = qa._MS_SCR; IMG = qa.IMG_RE
UNIT_TOK = {"m2","m3","cm2","cm3","mm2","mm3","dm2","dm3","km2","km3","s2"}
UNIT_TAIL = re.compile(u"(平方|立方|米|厘米|毫米|千克|克|吨|秒|小时|分钟|公顷|千米|焦耳|帕|瓦特|升|毫升|辆|件|人|天|元|次|分|℃|°C)")
PHY_LET = set(u"vpsFrhηkfdtmgωθμσλδρl")
ALG_OP = set(u"(（=＝+＋-−×÷·/^")
SEQ_WORD = re.compile(u"(数列|前\s*n\s*项和|通项|等差|等比|公差|首项|样本)")
POW_WORD = re.compile(u"(平方|立方|面积|体积|乘方|幂|多项式|二次|完全平方|平方差|展开式|函数|化简|因式|解方程|周长|半径|直径|棱长)")

def alg_side(ch):
    return ch in ALG_OP or ch.isalpha()

def paired_letters(blob):
    """同字母同时配 1/2（或 1/3）编号，判下标对，如 x1、x2 方程根。"""
    seen = {}
    for mm in MS.finditer(blob):
        tt = mm.group()
        if tt[0].isupper(): continue
        seen.setdefault(tt[0], set()).add(tt[1])
    return {L for L, d in seen.items() if len(d) >= 2}

def classify(blob, m, subj, paired):
    t = m.group(); prev = blob[m.start()-1] if m.start() > 0 else ""
    nxt = blob[m.end()] if m.end() < len(blob) else ""
    # 单位 / 数值后
    if t in UNIT_TOK: return "E"
    if prev in u"0123456789.%": return "E"
    if UNIT_TAIL.match(nxt) or nxt in u"mgsNPaJLWkV": return "E"
    # 并列/样本下标；数字 0/1 基本是下标或系数（x⁰=1、x¹=x 一般省略）
    if nxt in u"、，,；": return "D"
    if t[1] in u"01": return "D"
    if t[0] in paired: return "D"
    if SEQ_WORD.search(blob): return "D"
    # 物理量/参数编号下标（跨学科：p 概率压强、μ/σ 参数、d 直径、h 高编号、l 直线）
    if t[0] in PHY_LET: return "C"
    alg = alg_side(prev) and alg_side(nxt)
    weak = alg_side(prev) or alg_side(nxt)
    if u"数学" in subj:
        if alg and POW_WORD.search(blob): return "A"
        if alg: return "B"
    return "E"

buck = collections.Counter(); qtag = collections.Counter(); rows = []
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions"):
    subj = smap.get(r["resource_id"], "")
    if not any(k in subj for k in (u'数学', u'物理', u'化学', u'科学')):
        n += 1; continue
    fields = {"stem":r["stem"] or "", "opts":r["options"] or "", "ans":r["answer"] or "", "anl":r["analysis"] or ""}
    clean = {f: IMG.sub("", s) for f, s in fields.items()}
    blob = " ".join(clean.values())
    if any(c in SCR for c in blob) or "^" in blob:
        n += 1; continue
    paired = paired_letters(blob)
    tags = collections.Counter(); ctx = []
    for f, s in clean.items():
        for m in MS.finditer(s):
            if m.group()[0].isupper(): continue
            tag = classify(blob, m, subj, paired); tags[tag] += 1; buck[tag] += 1
            if tag in ("A", "B"):
                a, b = max(0, m.start()-10), min(len(s), m.end()+10)
                ctx.append((f, m.group(), s[a:b].replace("\n", " ")))
    if tags["A"] or tags["B"]:
        top = "A" if tags["A"] else "B"
        qtag[top] += 1
        if len(rows) < 300:
            rows.append((r["id"], r["qtype"], subj, tags["A"], tags["B"], " | ".join(x[2] for x in ctx[:3])))
    n += 1

print("扫描", n)
print("token 分层:", dict(buck))
print("A/B 题:", dict(qtag))
print("\n--- A 样例 ---")
for x in [y for y in rows if y[3]][:25]:
    print("  ", x[0], x[1], x[2], "A", x[3], "|", x[5][:75])
with open(os.path.join(ROOT, "data", "export", "d507_exp_sem2_AB.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid","qtype","subject","a","b","ctx"]); w.writerows(rows)
con.close()
