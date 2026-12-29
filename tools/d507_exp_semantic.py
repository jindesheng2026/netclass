# -*- coding: utf-8 -*-
"""指数平铺 前后语义判据扫描（只读 dry）。
逐 token（小写字母+单数字）按前后语境分类：
  ALG  代数幂次候选：两侧是运算符/括号/相邻字母，嵌入代数式
  UNIT 单位符号：在数值/运算符后，或属单位词表/后跟单位词
  SEQ  数列下标：题干含数列/通项/等差等比语境
  SCI  科学记数 10^n（另案 c_sci_sup）
输出规模、分层计数、样例与抽样 CSV。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

MS = qa._MS_POW
SCR = qa._MS_SCR
# 单位符号 token（字母+数字 本身就是单位）
UNIT_TOK = {"m2","m3","cm2","cm3","mm2","mm3","dm2","dm3","km2","km3","s2",
            "m2","cm","dm","mm","km","kg","mg","min","ha"}
UNIT_TAIL_WORD = re.compile(u"(平方|立方|米|厘米|毫米|千克|克|吨|秒|小时|分钟|公顷|千米|焦耳|帕|瓦特|升|毫升|辆|件|人|天|元|次|分|℃|°C)")
ALG_OP = set(u"(（=＝+＋-−×÷·/^")
SEQ_WORD = re.compile(u"(数列|前\s*n\s*项和|通项|等差|等比|公差|首项)")
SCI = re.compile(u"×\s*10\s*[0-9]|10\s*\^")

def classify(blob, m, ctx_text):
    t = m.group()
    prev = blob[m.start()-1] if m.start() > 0 else ""
    nxt = blob[m.end()] if m.end() < len(blob) else ""
    # E4 科学记数
    if SCI.search(blob[max(0,m.start()-4):m.end()+2]):
        return "SCI", t
    # E1 数列下标：字母+n，且题干/解析有数列语境
    if re.match(u"^[a-z]n$", t) and SEQ_WORD.search(ctx_text):
        return "SEQ", t
    # E2 单位：token 在单位词表 / 前为数字或数值连接符 / 后接单位汉字或单位字母
    if t in UNIT_TOK:
        return "UNIT", t
    if prev in u"0123456789.%":
        return "UNIT", t
    if UNIT_TAIL_WORD.match(nxt) or nxt in u"mgsNPaJLWkV":
        return "UNIT", t
    # ALG：两侧为代数语境
    prev_alg = prev in ALG_OP or prev.isalpha() or prev in u"𝑥𝑦"
    nxt_alg = nxt in ALG_OP or nxt.isalpha() or nxt in u"𝑥𝑦"
    if prev_alg and nxt_alg:
        return "ALG", t
    # 单侧代数（括号内/式尾）弱候选
    if prev_alg or nxt_alg:
        return "WEAK", t
    return "OTHER", t

buck = collections.Counter()
qalg = collections.Counter()
rows = []
n = 0
for r in con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions"):
    qd = dict(r); subj = smap.get(r["resource_id"], "")
    if not any(k in subj for k in (u'数学', u'物理', u'化学', u'科学')):
        n += 1; continue
    fields = {"stem":qd["stem"] or "", "opts":qd["options"] or "",
              "ans":qd["answer"] or "", "anl":qd["analysis"] or ""}
    blob = " ".join(fields.values())
    if any(c in SCR for c in blob) or "^" in blob:
        n += 1; continue
    tags = collections.Counter(); alg_ctx = []
    for fld, s in fields.items():
        for m in MS.finditer(s):
            if m.group()[0].isupper(): continue
            tag, tok = classify(blob, m, blob)
            tags[tag] += 1
            if tag in ("ALG", "WEAK"):
                a, b = max(0, m.start()-8), min(len(s), m.end()+8)
                alg_ctx.append((fld, tok, s[a:b].replace("\n"," ")))
            buck[tag] += 1
    if tags["ALG"] + tags["WEAK"] > 0:
        qalg["题数"] += 1
        if tags["ALG"] > 0: qalg["强"] += 1
        else: qalg["弱"] += 1
        if len(rows) < 200:
            rows.append((r["id"], r["qtype"], subj, tags["ALG"], tags["WEAK"],
                         " | ".join(x[2] for x in alg_ctx[:3])))
    n += 1

print("扫描", n)
print("token 分层:", dict(buck))
print("代数候选题:", dict(qalg))
print("\n--- 样例 ---")
for x in rows[:30]:
    print("  ", x[0], x[1], x[2], "ALG", x[3], "WEAK", x[4], "|", x[5][:80])

with open(os.path.join(ROOT, "data", "export", "d507_exp_semantic_sample.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid","qtype","subject","alg","weak","ctx"]); w.writerows(rows)
con.close()
